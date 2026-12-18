//! Each backend specifies how to invoke its interpreter in the practice directory.
use std::{
    fs,
    io::{self, Read, Seek},
    os::unix::process::CommandExt,
    path::Path,
    process::{Command, Stdio},
};

struct Interpreter {
    filename: &'static str,
    command: &'static [&'static str],
}

fn interpreter(language: &str) -> io::Result<Interpreter> {
    match language {
        "python" => Ok(Interpreter {
            filename: "tehtava.py",
            command: &["python3", "-I", "-B", "-c", "import os, runpy, sys; sys.path.insert(0, os.getcwd()); runpy.run_path(sys.argv[1], run_name='__main__')"],
        }),
        _ => Err(io::Error::other("Tuntematon ohjelmointikieli.")),
    }
}

pub fn execute(
    language: &str,
    code: &[u8],
    input: &[u8],
    dir: &Path,
) -> io::Result<(bool, String, String)> {
    let backend = interpreter(language)?;
    fs::write(dir.join(backend.filename), code)?;
    let open_log = |name| {
        fs::OpenOptions::new()
            .create_new(true)
            .read(true)
            .write(true)
            .open(dir.join(name))
    };
    let mut stdin = open_log("stdin")?;
    use std::io::Write;
    stdin.write_all(input)?;
    stdin.rewind()?;
    let stdout = open_log("stdout")?;
    let stderr = open_log("stderr")?;
    let mut child = Command::new("timeout")
        .args([
            "--foreground",
            "-k",
            "1",
            "4",
            "prlimit",
            "--fsize=65536",
            "--as=268435456",
            "--core=0",
            "--",
        ])
        .args(backend.command)
        .arg(backend.filename)
        .current_dir(dir)
        .stdin(stdin)
        .env("PYGAME_HIDE_SUPPORT_PROMPT", "1")
        .env("SDL_VIDEODRIVER", "dummy")
        .env("SDL_AUDIODRIVER", "dummy")
        .env("OPENBLAS_NUM_THREADS", "1")
        .stdout(stdout.try_clone()?)
        .stderr(stderr.try_clone()?)
        .process_group(0)
        .spawn()?;
    let pid = child.id();
    let status = child.wait()?;
    let _ = Command::new("kill")
        .args(["-KILL", "--", &format!("-{pid}")])
        .stderr(Stdio::null())
        .status();
    let read = |mut file: fs::File| -> io::Result<String> {
        file.rewind()?;
        let mut bytes = Vec::new();
        file.take(65536).read_to_end(&mut bytes)?;
        Ok(String::from_utf8_lossy(&bytes).into_owned())
    };
    let out = read(stdout)?;
    let mut err = read(stderr)?;
    if matches!(status.code(), Some(124 | 137)) {
        err.push_str("\nSuoritusaika loppui.");
    }
    if out.len() >= 65536 || err.len() >= 65536 {
        err.push_str("\nTuloste on liian pitkä.");
        return Ok((false, out, err));
    }
    Ok((status.success(), out, err))
}
