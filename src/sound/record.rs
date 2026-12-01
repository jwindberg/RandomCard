//! Recording sound from the microphone into a stack's sound, for
//! `record sound` and the RecordIt external. The microphone is opened on a
//! thread of its own and read until it's told to stop or reaches its limit;
//! the samples become a mono 16-bit sound at 22,050 a second, as HyperCard
//! kept its recorded sounds.

use std::sync::atomic::{AtomicBool, Ordering};
use std::time::Duration;

use crate::model::Sound;

/// What a microphone heard: interleaved samples, -1 to 1.
pub struct Recording {
    pub samples: Vec<f32>,
    pub channels: u16,
    pub rate: u32,
}

/// Records until `stop` is set or `limit` has been heard, calling
/// `started` once the microphone is open. Tests use a stand-in for the
/// microphone.
pub type Recorder = fn(stop: &AtomicBool, limit: Duration, started: &mut dyn FnMut()) -> Result<Recording, String>;

/// The rate recorded sounds are kept at.
pub const RATE: u32 = 22_050;

/// The system's default microphone.
pub fn microphone(stop: &AtomicBool, limit: Duration, started: &mut dyn FnMut()) -> Result<Recording, String> {
    use rodio::Source;
    use rodio::microphone::MicrophoneBuilder;
    let none = |e: &dyn std::fmt::Display| format!("Can't record: no microphone ({e})");
    let mic = MicrophoneBuilder::new()
        .default_device()
        .map_err(|e| none(&e))?
        .default_config()
        .map_err(|e| none(&e))?
        .open_stream()
        .map_err(|e| format!("Can't record: the microphone wouldn't open ({e})"))?;
    let (channels, rate) = (mic.channels().get(), mic.sample_rate().get());
    let most = (limit.as_secs_f64() * rate as f64 * channels as f64) as usize;
    started();
    let mut samples = Vec::with_capacity(most.min(rate as usize * channels as usize * 60));
    for s in mic {
        if samples.len() >= most || stop.load(Ordering::Relaxed) {
            break;
        }
        samples.push(s);
    }
    Ok(Recording { samples, channels, rate })
}

/// A recording as a stack's sound: mixed down to one channel and
/// resampled to `RATE`.
pub fn to_sound(name: &str, r: &Recording) -> Sound {
    let channels = r.channels.max(1) as usize;
    let mono: Vec<f32> = r.samples.chunks(channels).map(|c| c.iter().sum::<f32>() / c.len() as f32).collect();
    let step = r.rate.max(1) as f64 / RATE as f64;
    let count = (mono.len() as f64 / step) as usize;
    let samples = (0..count)
        .map(|i| {
            let at = i as f64 * step;
            let (j, t) = (at as usize, (at - at.floor()) as f32);
            let a = mono.get(j).copied().unwrap_or(0.0);
            let b = mono.get(j + 1).copied().unwrap_or(a);
            ((a + (b - a) * t).clamp(-1.0, 1.0) * 32767.0).round() as i16
        })
        .collect();
    Sound { name: name.to_string(), rate: RATE as f32, base_note: 60, loop_start: 0, loop_end: 0, samples }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn recordings_become_mono_sounds() {
        // A second of stereo at 44,100: left full, right silent.
        let samples: Vec<f32> = (0..44_100).flat_map(|_| [1.0, 0.0]).collect();
        let s = to_sound("Hello", &Recording { samples, channels: 2, rate: 44_100 });
        assert_eq!((s.name.as_str(), s.rate, s.samples.len()), ("Hello", 22_050.0, 22_050));
        assert!(s.samples.iter().all(|v| *v == 16_384));
    }
}

