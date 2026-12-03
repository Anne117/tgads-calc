"""Tests for tgads."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tgads.py"
CH = ROOT / "examples/channels.csv"


def run(*args, check=True):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                          capture_output=True, text=True, check=check)


def test_cpm():
    res = run("cpm", "--price", "3675", "--impressions", "5250")
    assert "700" in res.stdout


def test_cpl():
    res = run("cpl", "--spend", "30000", "--results", "120")
    assert "250" in res.stdout


def test_plan_profitable():
    res = run("plan", CH, "--cpl", "250", "--sell-cpl", "400", "--fee", "15000")
    assert "Маржа" in res.stdout
    assert "45" in res.stdout


def test_plan_negative_margin():
    res = run("plan", CH, "--cpl", "250", "--sell-cpl", "50", "--fee", "0", check=False)
    assert res.returncode == 1
    assert "убыточен" in res.stderr


def test_breakeven():
    res = run("breakeven", "--costs", "20000")
    assert "Безубыточность" in res.stdout
    assert "Минимум клиентов" in res.stdout


def test_bad_csv(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("channel,price\n@x,100\n", encoding="utf-8")
    res = run("plan", bad, check=False)
    assert res.returncode == 2
    assert "нет колонок" in res.stderr
