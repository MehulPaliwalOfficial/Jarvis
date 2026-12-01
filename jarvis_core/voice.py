"""Optional push-to-talk input and local speech output.

SpeechRecognition's Google recognizer sends captured audio to Google's speech
service. Recording occurs only after an explicit listen() call from the UI.
Text-to-speech uses pyttsx3 locally when installed.
"""
from __future__ import annotations


class VoiceUnavailable(RuntimeError):
    pass


class VoiceService:
    def __init__(self) -> None:
        try:
            import speech_recognition as sr
            self._sr = sr
        except ImportError:
            self._sr = None
        try:
            import pyttsx3
            self._tts = pyttsx3.init()
        except Exception:
            self._tts = None

    @property
    def input_available(self) -> bool:
        return self._sr is not None

    @property
    def output_available(self) -> bool:
        return self._tts is not None

    def listen(self) -> str:
        if self._sr is None:
            raise VoiceUnavailable("Install the optional voice packages from requirements-voice.txt.")
        recognizer = self._sr.Recognizer()
        try:
            with self._sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.4)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=12)
            # Explicitly cloud-based recognition; never record in the background.
            return recognizer.recognize_google(audio)
        except self._sr.WaitTimeoutError:
            raise VoiceUnavailable("No speech was detected before the listening timeout.") from None
        except self._sr.UnknownValueError:
            raise VoiceUnavailable("The speech could not be understood. Try again.") from None
        except self._sr.RequestError:
            raise VoiceUnavailable("Google speech recognition is unavailable. Check your connection.") from None
        except OSError:
            raise VoiceUnavailable("The microphone could not be opened. Check its connection and permissions.") from None

    def speak(self, text: str) -> None:
        if self._tts is None:
            raise VoiceUnavailable("Install pyttsx3 to enable local speech output.")
        self._tts.say(text[:4000])
        self._tts.runAndWait()
