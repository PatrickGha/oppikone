mod runner;
use std::{
    env, fs,
    io::{self, Read, Write},
    path::{Path, PathBuf},
    process::{Command, ExitCode, Stdio},
};

fn sql(db: &Path, query: &str, readonly: bool) -> io::Result<String> {
    let mut cmd = Command::new("sqlite3");
    cmd.args([
        "-batch",
        "-noheader",
        "-init",
        "/dev/null",
        "-cmd",
        ".timeout 3000",
    ]);
    if readonly {
        cmd.arg("-readonly");
    }
    let output = cmd.arg(db).arg(query).output()?;
    if !output.status.success() {
        return Err(io::Error::other(String::from_utf8_lossy(&output.stderr)));
    }
    Ok(String::from_utf8_lossy(&output.stdout)
        .trim_end_matches('\n')
        .to_string())
}

fn state_db() -> io::Result<PathBuf> {
    let base = env::var_os("XDG_STATE_HOME")
        .map(PathBuf::from)
        .filter(|p| p.is_absolute())
        .or_else(|| env::var_os("HOME").map(|h| PathBuf::from(h).join(".local/state")))
        .ok_or_else(|| io::Error::other("Kotihakemisto puuttuu."))?;
    let dir = base.join("oppikone");
    fs::create_dir_all(&dir)?;
    let db = dir.join("trainer.sqlite3");
    sql(
        &db,
        "CREATE TABLE IF NOT EXISTS completed(id INTEGER PRIMARY KEY);
         CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY, due INTEGER NOT NULL, interval_seconds INTEGER NOT NULL);
         CREATE TABLE IF NOT EXISTS assisted(id INTEGER PRIMARY KEY);
         CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL)",
        false,
    )?;
    Ok(db)
}

fn exercise_id(db: &Path, value: &str) -> io::Result<u32> {
    let id: u32 = value
        .parse()
        .map_err(|_| io::Error::other("Virheellinen tehtävä."))?;
    if sql(db, &format!("SELECT id FROM exercises WHERE id={id}"), true)?.is_empty() {
        return Err(io::Error::other("Virheellinen tehtävä."));
    }
    Ok(id)
}

fn missing_requirements(code: &[u8], requirements: &str) -> io::Result<Vec<String>> {
    let mut child = Command::new("python3")
        .args(["-I", "-B", "-c", include_str!("check.py")])
        .args(requirements.lines())
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    child.stdin.take().unwrap().write_all(code)?;
    let output = child.wait_with_output()?;
    if !output.status.success() {
        return Err(io::Error::other("Koodin tarkistaminen epäonnistui."));
    }
    Ok(String::from_utf8_lossy(&output.stdout)
        .lines()
        .map(str::to_string)
        .collect())
}

const HARD_INTERVAL: &str = "max(1200, min(7200, interval_seconds / 2))";
const EASY_INTERVAL: &str = "max(86400, min(31536000, interval_seconds * 2))";

fn decode_hex(s: &str) -> io::Result<Vec<u8>> {
    (0..s.len())
        .step_by(2)
        .map(|i| {
            u8::from_str_radix(&s[i..i + 2], 16)
                .map_err(|_| io::Error::other("Virheellinen harjoitustieto."))
        })
        .collect()
}

fn exercise_files(db: &Path, id: u32) -> io::Result<Vec<(String, Vec<u8>, Option<Vec<u8>>)>> {
    let rows = sql(db, &format!("SELECT hex(name),hex(content),CASE WHEN expected IS NULL THEN '-' ELSE hex(expected) END FROM exercise_files WHERE exercise_id={id}"), true)?;
    rows.lines()
        .map(|row| {
            let fields: Vec<_> = row.split('|').collect();
            let name = String::from_utf8(decode_hex(fields[0])?).map_err(io::Error::other)?;
            let expected = if fields[2] == "-" {
                None
            } else {
                Some(decode_hex(fields[2])?)
            };
            Ok((name, decode_hex(fields[1])?, expected))
        })
        .collect()
}

fn advanced_settings(db: &Path) -> io::Result<()> {
    // Let the desktop's trusted authentication agent handle the administrator password.
    let status = Command::new("/usr/bin/pkexec")
        .args(["--disable-internal-agent", "/usr/bin/true"])
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status()
        .map_err(|_| io::Error::other("Järjestelmän ylläpitäjätunnistus ei ole käytettävissä."))?;
    if !status.success() {
        return Err(io::Error::other(
            "Ylläpitäjän tunnistautuminen peruutettiin tai epäonnistui.",
        ));
    }
    println!("ready");
    io::stdout().flush()?;
    let mut selection = String::new();
    io::stdin().read_line(&mut selection)?;
    if selection.trim().is_empty() {
        return Ok(());
    }
    let section: u32 = selection
        .trim()
        .parse()
        .map_err(|_| io::Error::other("Virheellinen osio."))?;
    if sql(
        db,
        &format!("SELECT id FROM sections WHERE id={section}"),
        true,
    )?
    .is_empty()
    {
        return Err(io::Error::other("Virheellinen osio."));
    }
    let exercise_ids = sql(db, &format!("SELECT group_concat(id, ',') FROM (SELECT id FROM exercises WHERE section_id={section} ORDER BY position)"), true)?;
    let first = exercise_ids.split(',').next().unwrap_or_default();
    let count = exercise_ids.split(',').count();
    // A fully completed section can be revisited: make its first exercise due.
    // Leave its existing interval and completion history intact.
    sql(&state_db()?, &format!(
        "BEGIN IMMEDIATE;
         INSERT INTO settings VALUES ('start_section', '{section}') ON CONFLICT(key) DO UPDATE SET value=excluded.value;
         UPDATE reviews SET due=min(due,unixepoch()) WHERE id={first}
         AND (SELECT count(*) FROM reviews WHERE id IN ({exercise_ids}))={count};
         COMMIT;"
    ), false)?;
    println!("ok");
    Ok(())
}

fn app() -> io::Result<()> {
    let exe = env::current_exe()?;
    let assets = exe.parent().unwrap();
    let db = assets.join("curriculum.sqlite3");
    let args: Vec<_> = env::args().skip(1).collect();
    match args.as_slice() {
        [] => {
            let status = Command::new("wish")
                .arg(assets.join("trainer.tcl"))
                .arg(exe)
                .status()?;
            if !status.success() {
                return Err(io::Error::other("Ikkunan avaaminen epäonnistui."));
            }
        }
        [action] if action == "advanced" => advanced_settings(&db)?,
        [action] if action == "sections" => {
            println!("{}", sql(&db, "SELECT s.id,s.part,s.number,hex(s.title),(SELECT group_concat(id, ',') FROM (SELECT id FROM exercises WHERE section_id=s.id ORDER BY position)) FROM sections s ORDER BY s.part,s.number", true)?);
        }
        [action] if action == "lessons" => {
            println!("{}", sql(&db, "SELECT e.id FROM exercises e JOIN sections s ON s.id=e.section_id ORDER BY s.part,s.number,e.position", true)?);
        }
        [action, id] if action == "lesson" => {
            let id = exercise_id(&db, id)?;
            println!("{}", sql(&db, &format!("SELECT hex(e.title),hex(e.task),hex(e.hint),hex(e.starter),hex(s.material || CASE WHEN e.material='' THEN '' ELSE char(10)||char(10)||e.material END),s.part,s.number,hex(s.title),hex(s.source_url),hex(e.input),hex((SELECT credits FROM attribution)),e.position,(SELECT count(*) FROM exercises WHERE section_id=e.section_id) FROM exercises e JOIN sections s ON s.id=e.section_id WHERE e.id={id}"), true)?);
        }
        [action] if action == "completed" => {
            println!("{}", sql(&state_db()?, "SELECT id FROM completed", true)?)
        }
        [action] if action == "reviews" => {
            println!(
                "{}",
                sql(
                    &state_db()?,
                    "SELECT id,due FROM reviews ORDER BY due",
                    true
                )?
            );
        }
        [action] if action == "settings" => {
            println!("{}", sql(&state_db()?, "SELECT key, CASE WHEN key='warning' AND value LIKE 'today:%' THEN CASE WHEN value='today:'||date('now','localtime') THEN 'today' ELSE 'always' END ELSE value END FROM settings", true)?);
        }
        [action, key, value] if action == "setting" => {
            let expression = match (key.as_str(), value.as_str()) {
                ("mode", "normal" | "hard")
                | ("theme", "dark" | "light")
                | ("warning", "always" | "never") => format!("'{value}'"),
                ("warning", "today") => "'today:'||date('now','localtime')".to_string(),
                _ => return Err(io::Error::other("Virheellinen asetus.")),
            };
            sql(&state_db()?, &format!("INSERT INTO settings VALUES ('{key}', {expression}) ON CONFLICT(key) DO UPDATE SET value=excluded.value"), false)?;
        }
        [action, id] if action == "assist" || action == "assisted" => {
            let id = exercise_id(&db, id)?;
            let state = state_db()?;
            if action == "assist" {
                sql(&state, &format!("INSERT OR IGNORE INTO assisted SELECT {id} WHERE NOT EXISTS (SELECT 1 FROM reviews WHERE id={id} AND due>unixepoch())"), false)?;
            }
            println!(
                "{}",
                sql(
                    &state,
                    &format!("SELECT count(*) FROM assisted WHERE id={id}"),
                    true
                )?
            );
        }
        [action, id] if action == "intervals" => {
            let id = exercise_id(&db, id)?;
            println!("{}", sql(&state_db()?, &format!(
                "SELECT {HARD_INTERVAL}, {EASY_INTERVAL} FROM
                 (SELECT COALESCE((SELECT interval_seconds FROM reviews WHERE id={id}), 0) AS interval_seconds)"
            ), true)?);
        }
        [action, id, rating] if action == "rate" => {
            let id = exercise_id(&db, id)?;
            let next = match rating.as_str() {
                "hard" => HARD_INTERVAL,
                "easy" => EASY_INTERVAL,
                _ => return Err(io::Error::other("Virheellinen arvio.")),
            };
            let next = format!("CASE WHEN EXISTS (SELECT 1 FROM assisted WHERE id={id}) THEN {HARD_INTERVAL} ELSE {next} END");
            sql(
                &state_db()?,
                &format!(
                    "BEGIN IMMEDIATE;
                 INSERT INTO reviews SELECT {id}, unixepoch() + {next}, {next}
                 FROM (SELECT 0 AS interval_seconds) WHERE true
                 ON CONFLICT(id) DO UPDATE SET interval_seconds = {next}, due = unixepoch() + {next}
                 WHERE due <= unixepoch();
                 INSERT OR IGNORE INTO completed VALUES ({id});
                 DELETE FROM assisted WHERE id={id}; COMMIT;"
                ),
                false,
            )?;
        }
        [action, id] if action == "run" || action == "check" => {
            let id = exercise_id(&db, id)?;
            let language = sql(
                &db,
                &format!("SELECT language FROM exercises WHERE id={id}"),
                true,
            )?;
            let mut code = Vec::new();
            io::stdin().take(65537).read_to_end(&mut code)?;
            if code.len() > 65536 {
                return Err(io::Error::other("Ohjelma on liian pitkä."));
            }
            let temp = Command::new("mktemp")
                .args(["-d", "/tmp/oppikone-trainer.XXXXXXXX"])
                .output()?;
            if !temp.status.success() {
                return Err(io::Error::other("Harjoituskansion luominen epäonnistui."));
            }
            let dir = PathBuf::from(String::from_utf8_lossy(&temp.stdout).trim());
            let input = decode_hex(&sql(
                &db,
                &format!("SELECT hex(input) FROM exercises WHERE id={id}"),
                true,
            )?)?;
            let files = exercise_files(&db, id)?;
            let result = (|| -> io::Result<_> {
                for (name, content, _) in &files {
                    fs::write(dir.join(name), content)?;
                }
                let result = runner::execute(&language, &code, &input, &dir)?;
                let incorrect_files: Vec<_> = files
                    .iter()
                    .filter_map(|(name, _, expected)| {
                        expected.as_ref().and_then(|expected| {
                            let path = dir.join(name);
                            let actual = fs::symlink_metadata(&path)
                                .ok()
                                .filter(|metadata| metadata.is_file() && metadata.len() <= 65536)
                                .and_then(|_| fs::read(&path).ok());
                            (actual.as_ref() != Some(expected)).then(|| name.clone())
                        })
                    })
                    .collect();
                Ok((result, incorrect_files))
            })();
            fs::remove_dir_all(&dir)?;
            let ((ok, out, err), incorrect_files) = result?;
            if action == "run" {
                println!("{}", if ok { "ok" } else { "error" });
            } else {
                let expected = sql(
                    &db,
                    &format!("SELECT hex(expected) FROM exercises WHERE id={id}"),
                    true,
                )?;
                let expected =
                    String::from_utf8(decode_hex(&expected)?).map_err(io::Error::other)?;
                let requirements = sql(
                    &db,
                    &format!("SELECT requirements FROM exercises WHERE id={id}"),
                    true,
                )?;
                let mut feedback = Vec::new();
                if !ok {
                    feedback.push("Korjaa ohjelman suoritusvirhe.".to_string());
                } else {
                    let missing = missing_requirements(&code, &requirements)?;
                    if !missing.is_empty() {
                        feedback.push(format!("Puuttuu: {}.", missing.join(", ")));
                    }
                    if !incorrect_files.is_empty() {
                        feedback.push(format!(
                            "Tarkista tiedostojen sisältö: {}.",
                            incorrect_files.join(", ")
                        ));
                    }
                    if out.strip_suffix('\n').unwrap_or(&out) != expected {
                        feedback.push("Tuloste ei vastaa tehtävän tavoitetta.".to_string());
                    }
                }
                println!("{}", if feedback.is_empty() { "pass" } else { "retry" });
                println!("{}", feedback.join(" "));
            }
            print!("{out}");
            if !err.is_empty() {
                println!("\n{err}");
            }
        }
        _ => return Err(io::Error::other("Tuntematon toiminto.")),
    }
    Ok(())
}

fn main() -> ExitCode {
    match app() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("{e}");
            ExitCode::FAILURE
        }
    }
}
