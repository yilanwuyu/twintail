use std::{
    fs,
    path::PathBuf,
    process::{Command, Stdio},
};

use crate::Error;

const HELPER_FILE: &str = "get_waf_token.py";

/// Fallback copy of the helper, used when it is not installed next to the
/// executable or in the working directory (e.g. a standalone release build).
const HELPER_SOURCE: &str = include_str!("../../../tools/get_waf_token.py");

/// Looks for `get_waf_token.py` in the places it is usually installed.
///
/// Checked in order: `$TWINTAIL_WAF_HELPER`, `./tools/`, `./`, then the same
/// two locations next to the executable.
fn find_helper() -> Option<PathBuf> {
    let mut candidates = Vec::new();

    if let Some(path) = std::env::var_os("TWINTAIL_WAF_HELPER") {
        candidates.push(PathBuf::from(path));
    }

    if let Ok(cwd) = std::env::current_dir() {
        candidates.push(cwd.join("tools").join(HELPER_FILE));
        candidates.push(cwd.join(HELPER_FILE));
    }

    if let Ok(exe) = std::env::current_exe()
        && let Some(dir) = exe.parent()
    {
        candidates.push(dir.join("tools").join(HELPER_FILE));
        candidates.push(dir.join(HELPER_FILE));
    }

    candidates.into_iter().find(|path| path.is_file())
}

/// Finds a working python interpreter.
fn find_python() -> Option<(&'static str, Vec<&'static str>)> {
    let candidates: [(&'static str, Vec<&'static str>); 3] =
        [("python", vec![]), ("python3", vec![]), ("py", vec!["-3"])];

    candidates.into_iter().find(|(program, args)| {
        Command::new(program)
            .args(args)
            .arg("--version")
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status()
            .map(|status| status.success())
            .unwrap_or(false)
    })
}

/// Returns the helper script, writing the embedded copy to a temporary
/// directory when no installed copy can be found.
fn helper_path() -> Result<PathBuf, Error> {
    if let Some(path) = find_helper() {
        return Ok(path);
    }

    let dir = std::env::temp_dir().join("twintail");
    fs::create_dir_all(&dir)?;

    let path = dir.join(HELPER_FILE);
    fs::write(&path, HELPER_SOURCE)?;

    Ok(path)
}

/// Opens the captcha page with `tools/get_waf_token.py` and returns the token.
///
/// The helper prints its progress to stderr (which is passed straight through,
/// so the user sees when the browser opens) and the token to stdout.
pub fn solve(url: &str, proxy: Option<&str>) -> Result<String, Error> {
    let helper = helper_path()?;

    let (python, python_args) = find_python().ok_or_else(|| {
        Error::Captcha("no python interpreter found (tried python, python3 and py -3)".into())
    })?;

    let mut command = Command::new(python);
    command.args(&python_args).arg(&helper);

    if let Some(proxy) = proxy {
        command.arg("--proxy").arg(proxy);
    }

    let output = command
        .arg(url)
        .stdout(Stdio::piped())
        .stderr(Stdio::inherit())
        .output()?;

    if !output.status.success() {
        return Err(Error::Captcha(
            "the captcha helper exited without printing a token".into(),
        ));
    }

    String::from_utf8_lossy(&output.stdout)
        .lines()
        .rev()
        .map(str::trim)
        .find(|line| !line.is_empty())
        .map(str::to_string)
        .ok_or_else(|| Error::Captcha("the captcha helper did not print a token".into()))
}
