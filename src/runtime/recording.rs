//! Recording sound: `record sound "name" [for n seconds]`, and RecordIt
//! (Polly's external), built on it. The microphone records on a thread of
//! its own while the script waits out the time, or shows a dialog until
//! Stop is clicked. The sound goes into the stack, replacing one of the same
//! name, for `play` to play. Anything that keeps it from recording (no
//! microphone, no permission) goes in the result; the script carries on.

use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::Duration;

use super::interp::{Interp, R};
use super::world::{Dialog, DialogReply};

/// The longest a recording with no time given can run.
const LONGEST: Duration = Duration::from_secs(300);

impl Interp {
    /// Record into the stack's sound `name`, for `time`, or until the user
    /// clicks Stop.
    pub(super) fn record_sound(&mut self, name: &str, time: Option<Duration>) -> R<()> {
        self.result.clear();
        let name = name.trim().to_string();
        if name.is_empty() {
            return super::interp::err("A recorded sound needs a name");
        }
        let stop = Arc::new(AtomicBool::new(false));
        let (tx, rx) = std::sync::mpsc::channel();
        let recorder = self.recorder;
        let limit = time.unwrap_or(LONGEST);
        let flag = stop.clone();
        let thread = std::thread::spawn(move || {
            recorder(&flag, limit, &mut || {
                let _ = tx.send(());
            })
        });
        // Until the microphone is open, there's nothing to wait for.
        let started = rx.recv_timeout(Duration::from_secs(5)).is_ok();
        let waited = if !started {
            Ok(())
        } else if let Some(t) = time {
            self.watch_pause(t)
        } else {
            let prompt = format!("Recording \"{name}\"… Click Stop when you're done.");
            self.dialog(Dialog::Answer { prompt, buttons: vec!["Stop".into()] }).map(|_: DialogReply| ())
        };
        stop.store(true, Ordering::Relaxed);
        let heard = thread.join().unwrap_or_else(|_| Err("Can't record: the microphone stopped".into()));
        // Stopped with Command-period: nothing is kept.
        waited?;
        match heard {
            Ok(r) if started => {
                let sound = crate::sound::record::to_sound(&name, &r);
                let mut w = self.w();
                let sounds = &mut w.stack.sounds;
                let id = sounds.iter().find(|(_, s)| s.name.eq_ignore_ascii_case(&name)).map(|(id, _)| *id);
                let id = id.unwrap_or_else(|| sounds.keys().max().map_or(1, |m| m + 1).max(1));
                sounds.insert(id, sound);
                w.dirty = true;
            }
            Ok(_) => self.result = "Can't record: the microphone didn't start".into(),
            Err(e) => self.result = e,
        }
        Ok(())
    }

    /// RecordIt "res", name, seconds | true: Polly's recorder. A number of
    /// seconds records that long; otherwise until Stop.
    pub(super) fn record_it(&mut self, args: &[String]) -> R<()> {
        let arg = |i: usize| args.get(i).map(|a| a.trim().to_string()).unwrap_or_default();
        if !arg(0).eq_ignore_ascii_case("res") {
            self.result = format!("RecordIt records into the stack (\"res\"), not \"{}\"", arg(0));
            return Ok(());
        }
        let time = arg(2).parse::<f64>().ok().filter(|s| *s > 0.0).map(Duration::from_secs_f64);
        self.record_sound(&arg(1), time)
    }
}
