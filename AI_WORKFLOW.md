# Lokale Prüfung mit Codex

Codex prüft die Änderungen und die Tests. Die Befehle in tools/ai_team.py sind optional und verwenden ausschließlich die Codex-CLI. Der lokale Testlauf setzt Linux, Bubblewrap, Python 3.12 und die Abhängigkeiten aus requirements.txt voraus. Die Windows-Prüfung erfolgt in GitHub Actions.

1. Auf unstable mit aktuellem origin/unstable arbeiten und mit `python tools/ai_team.py doctor` die Umgebung prüfen.
2. `python tools/ai_team.py review` führt isolierte Tests, die lesende Prüfung und einen abschließenden Testlauf aus. Mit `--fix` darf Codex im freigegebenen Umfang korrigieren. Standardmäßig gibt es höchstens drei Runden.
3. Nur den überprüften Stand committen. Bei verändertem Inhalt erneut prüfen. Berichte liegen unter `.ai-team/`.
4. `python tools/ai_team.py publish --approved-head "$(git rev-parse HEAD)"` prüft den sauberen Arbeitsbaum, den überprüften Inhalt und die entfernte Basis vor dem Upload auf unstable.
5. Die GitHub-Builds für Linux und Windows, die signierten Manifeste und die Testveröffentlichung prüfen. Stable braucht eine separate Freigabe.
