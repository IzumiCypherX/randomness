# Python-Based Bluetooth Multi-device audio syncing

A simple python script which I made to sync two paired bluetooth deadphones to a Windows 11 system using `Windows WASAPI` through `PyAudioWPatch`.

The script creates a loopback device from the main speaker of the system and then it must be muted. <br> 
The sound stream from this audio device is sent to the a sampler pipeline which resamples it, if needed. <br>
Each resampled stream is sent to it's respective thread device and is mirrored.

---

Tested under normal conditions with two bluetooth devices with two different sampling rates, the latency was observed to be:

|condition                |   latency|
|-------------------------|----------|
|no resampling (48KHz)    |_~70ms_     |
|with resampling (44.1KHz)|_~200ms_    |
|maximum observed         |_~360ms-400ms_ |

---

## Key Features
- Uses a thread based system for independent output frequency matching (44.1KHz CD - 48KHz DVD)
- Uses scipy to resample audio outputs to eliminate output buffer

---

## Setbacks
- Completely Hardcoded
- Need to disable Windows Headset Profile(HSP) for each headphone and the sound is limited to A2DP Playback
- Windows-only solution won't work on Linux's ALSA(Advaned Linux Sound Architechture)

---

## TODO
- Add options for upto 4 devices
- Dynamic Audio Sampling Rate 
- Dynamic Headphone addition
- Add support for Linux's ALSA A2DP sink via wireplumber using the headset monitor loopback devices