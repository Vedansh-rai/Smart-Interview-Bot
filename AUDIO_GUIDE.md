# 🔊 Audio Feature Guide

## Overview
The Interview Prep Bot now includes **text-to-speech (TTS)** functionality to read questions and answers aloud!

## Features

### 1. **Text-to-Speech**
- ✅ Reads each question aloud
- ✅ Reads sample answers (first 200 characters)
- ✅ Cross-platform support:
  - **macOS**: Uses built-in `say` command
  - **Windows**: Uses PowerShell Speech API
  - **Linux**: Uses `espeak` (install with: `sudo apt-get install espeak`)

### 2. **Interactive Controls**
- **Enable audio**: Type `audio on` when prompted
- **Disable audio**: Type `audio off` or `stop audio`
- **Pause between questions**: Press Enter to continue
- **Mid-interview control**: Can disable audio anytime

### 3. **Smart Features**
- Auto-cleans text (removes markdown *, _, newlines)
- Summarizes long answers for better audio experience
- Silent fallback if TTS not available (no errors)
- Adjustable pauses between questions

## How to Use

### Step 1: Start the Bot
```bash
python3 run_bot.py
```

### Step 2: Enter Company and Role
```
Company: Netflix
Role: Backend Engineer
```

### Step 3: Enable Audio
```
🔊 Audio Options:
   Type 'audio on' to enable text-to-speech
   Type 'audio off' to disable
   Press Enter to continue without audio

➤ audio on
```

### Step 4: Listen to Questions
The bot will:
1. Read the question aloud
2. Display it on screen
3. Read the answer summary
4. Pause for you to review
5. Wait for Enter to continue

### Step 5: Navigate Through Questions
```
⏸️  Press Enter for next question (or 'stop audio' to disable audio)...
```

## Example Session

```
🔊 Audio Options:
➤ audio on

✅ Audio enabled! Questions will be read aloud.
[Voice: "Audio enabled. Starting interview questions."]

================================================================================
Q1. [Medium] Computer Fundamentals - Operating Systems
================================================================================

Explain the difference between process and thread.

[Voice: "Question 1. Explain the difference between process and thread."]

📝 SAMPLE ANSWER:
--------------------------------------------------------------------------------
A process is an independent execution unit with its own memory space...

[Voice: "Sample answer: A process is an independent execution unit..."]

⏸️  Press Enter for next question (or 'stop audio' to disable audio)...
```

## Commands

| Command | Action |
|---------|--------|
| `audio on` | Enable text-to-speech |
| `audio off` | Disable at start |
| `stop audio` | Disable mid-interview |
| `Enter` | Continue to next question |

## Technical Details

### macOS (Darwin)
```python
subprocess.run(['say', text])
```
- Uses built-in macOS TTS
- Natural sounding voices
- No installation needed

### Windows
```python
subprocess.run(['powershell', '-Command', 
  'Add-Type -AssemblyName System.Speech; 
   $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; 
   $speak.Speak("text")'])
```
- Uses .NET Speech API
- No installation needed

### Linux
```python
subprocess.run(['espeak', text])
```
- Requires: `sudo apt-get install espeak`
- Lightweight TTS engine

## Benefits

1. **Hands-free practice**: Listen while doing other tasks
2. **Better retention**: Audio + visual learning
3. **Accessibility**: Helpful for visual impairments
4. **Multitasking**: Listen during commute, exercise, etc.
5. **Interview simulation**: Mimics verbal questions

## Tips

1. **Use headphones** for better audio quality
2. **Adjust system volume** before starting
3. **Test with one question** first (type `audio on`)
4. **Disable if too slow**: Type `stop audio` anytime
5. **Silent mode default**: Audio off by default, no disruption

## Troubleshooting

### No sound?
- **macOS**: Should work out of the box
- **Windows**: Check PowerShell is available
- **Linux**: Install espeak: `sudo apt-get install espeak`

### Too fast/slow?
- Controlled by OS speech settings
- macOS: System Preferences → Accessibility → Speech
- Windows: Control Panel → Speech

### Errors?
- Audio feature fails silently
- Bot continues working without audio
- No impact on question display

## Future Enhancements

- [ ] Adjustable speech rate
- [ ] Voice selection (male/female)
- [ ] Read key points aloud
- [ ] Background music option
- [ ] Save audio to MP3 files
- [ ] Multiple language support

## Example Use Cases

### 1. Morning Commute
```bash
python3 run_bot.py
→ Google + Software Engineer
→ audio on
→ Listen during drive/transit
```

### 2. Workout Practice
```bash
python3 run_bot.py
→ Amazon + Backend Engineer
→ audio on
→ Listen while exercising
```

### 3. Before Bed Review
```bash
python3 run_bot.py
→ general + software engineer
→ audio on
→ Listen to CS fundamentals
```

---

**Ready to use!** Just run `python3 run_bot.py` and type `audio on` when prompted! 🎉
