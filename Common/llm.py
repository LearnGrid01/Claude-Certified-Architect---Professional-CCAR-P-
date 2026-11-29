"""Thin wrapper so labs can run in MOCK mode (default when no API key) or real mode."""
import os

def is_mock(flag=False):
    return flag or not os.environ.get("ANTHROPIC_API_KEY")

def client():
    import anthropic                      # imported lazily so MOCK mode needs no packages
    return anthropic.Anthropic()          # reads ANTHROPIC_API_KEY from the environment

def model_name():
    return os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")

def judge_model_name():
    return os.environ.get("JUDGE_MODEL", "claude-haiku-5-5")

def text_of(response):
    return "".join(b.text for b in response.content if getattr(b, "type", "") == "text")
