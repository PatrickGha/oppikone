mod runner;
use std::{
    env, fs,
    io::{self, Read},
    path::{Path, PathBuf},
    process::{Command, ExitCode},
};

fn sql(db: &Path, query: &str, readonly: bool) -> io::Result<String> {
    let mut cmd = Command::new("sqlite3");
    cmd.args(["-batch", "-noheader", "-init", "/dev/null"]);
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
        "CREATE TABLE IF NOT EXISTS completed(id INTEGER PRIMARY KEY)",
        false,
    )?;
    Ok(db)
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
        [action] if action == "lessons" => {
            println!("{}", sql(&db, "SELECT id,hex(title),hex(task),hex(hint),hex(starter) FROM exercises ORDER BY id", true)?);
        }
        [action] if action == "completed" => {
            println!("{}", sql(&state_db()?, "SELECT id FROM completed", true)?)
        }
        [action, id] if action == "run" => {
            let id: u32 = id
                .parse()
                .map_err(|_| io::Error::other("Virheellinen tehtävä."))?;
            let language = sql(
                &db,
                &format!("SELECT language FROM exercises WHERE id={id}"),
                true,
            )?;
            let expected = sql(
                &db,
                &format!("SELECT expected FROM exercises WHERE id={id}"),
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
            let result = runner::execute(&language, &code, &dir);
            fs::remove_dir_all(&dir)?;
            let (ok, out, err) = result?;
            let passed = ok && out.strip_suffix('\n').unwrap_or(&out) == expected;
            if passed {
                sql(
                    &state_db()?,
                    &format!("INSERT OR IGNORE INTO completed VALUES ({id})"),
                    false,
                )?;
            }
            println!(
                "{}",
                if passed {
                    "pass"
                } else if ok {
                    "retry"
                } else {
                    "error"
                }
            );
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
