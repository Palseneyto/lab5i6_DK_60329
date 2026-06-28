# Konwerter i Walidator Danych (Lab 5 i 6 - Projekt Końcowy)

Projekt realizuje kompletne zadanie z laboratoriów 5 i 6 ("Narzędzia w branży IT"). Jest to uniwersalne narzędzie do konwersji i walidacji danych obsługujące formaty **JSON**, **YAML** oraz **XML** w wersjach konsolowej (CLI) oraz graficznej (GUI).

Projekt posiada również automatyzację repozytorium Git z wymaganym podziałem na gałęzie `Task0` - `Task9` oraz skonfigurowany proces CI/CD w GitHub Actions.

---

## 📂 Struktura Projektu

- [installResources.ps1](file:///c:/Users/kowal/Desktop/lab%205%20i%206/installResources.ps1) — Skrypt PowerShell do automatycznej instalacji zależności PIP (Task 0).
- [converter_core.py](file:///c:/Users/kowal/Desktop/lab%205%20i%206/converter_core.py) — Rdzeń programu: parsery, walidatory składni, zapis i konwersja (Task 2-7).
- [converter_cli.py](file:///c:/Users/kowal/Desktop/lab%205%20i%206/converter_cli.py) — Interfejs konsolowy przyjmujący argumenty wejściowe (Task 1).
- [converter_gui.py](file:///c:/Users/kowal/Desktop/lab%205%20i%206/converter_gui.py) — Interfejs graficzny PyQt6 z wielowątkowym ładowaniem i zapisywaniem danych (Task 8-9).
- [test_converter.py](file:///c:/Users/kowal/Desktop/lab%205%20i%206/test_converter.py) — Automatyczne testy jednostkowe weryfikujące poprawność konwersji i walidacji.
- [setup_git.ps1](file:///c:/Users/kowal/Desktop/lab%205%20i%206/setup_git.ps1) — Skrypt PowerShell automatyzujący tworzenie historii gita z podziałem na gałęzie zadaniowe.
- [.github/workflows/naszaNazwaWorkflow.yml](file:///c:/Users/kowal/Desktop/lab%205%20i%206/.github/workflows/naszaNazwaWorkflow.yml) — Plik konfiguracyjny GitHub Actions do budowania `.exe` (Task 10).

---

## 🛠️ Instalacja Wymaganych Bibliotek

Aby zainstalować wszystkie wymagane zależności (PyYAML, PyQt6, PyInstaller), uruchom konsolę PowerShell w folderze projektu i wywołaj:

```powershell
./installResources.ps1
```

---

## 🚀 Instrukcja Uruchomienia

### 1. Wersja Konsolowa (CLI)
Sposób użycia:
```bash
python converter_cli.py <plik_wejsciowy> <plik_wyjsciowy>
```

**Przykłady:**
- Konwersja z JSON do YAML:
  ```bash
  python converter_cli.py dane.json dane.yaml
  ```
- Konwersja z YAML do XML:
  ```bash
  python converter_cli.py dane.yml dane.xml
  ```
- Konwersja z XML do JSON:
  ```bash
  python converter_cli.py dane.xml dane.json
  ```

### 2. Wersja Graficzna (GUI)
Interfejs graficzny został napisany przy użyciu PyQt6. Posiada nowoczesny ciemny motyw graficzny, podgląd na żywo zawartości oryginalnego i przekonwertowanego pliku, oraz asynchroniczne operacje I/O zapobiegające zamrażaniu interfejsu przy dużych plikach.

Aby uruchomić wersję GUI:
```bash
python converter_gui.py
```

---

## 🧪 Testy Jednostkowe
Aby uruchomić automatyczne testy sprawdzające poprawność walidacji błędów składniowych oraz bezstratną konwersję między formatami:
```bash
python -m unittest test_converter.py
```

---

## 🪵 Jak Automatycznie Przygotować Repozytorium na Git (Taski 0-9)

Zgodnie z wymaganiami zadania, praca nad poszczególnymi zadaniami musi być widoczna na osobnych gałęziach o nazwach typu `TaskX` (gdzie X to numer zadania).

Aby to ułatwić i umożliwić natychmiastowe zpushowanie kompletnej historii projektu, przygotowaliśmy skrypt **`setup_git.ps1`** wraz z plikiem pomocniczym **`setup_git.bat`**, który automatycznie obchodzi politykę zabezpieczeń Windows i **nie wymaga zainstalowanego lokalnie Pythona**. Skrypt ten automatycznie:
1. Inicjalizuje nowe repozytorium Git w folderze.
2. Tworzy gałęzie `Task0`, `Task1` ... `Task9`.
3. Dodaje odpowiedni stan kodu (od pustego szkieletu do pełnych funkcji) do każdej z gałęzi i zatwierdza je dedykowanymi commitami.
4. Tworzy poprawne scalenia (merge) gałęzi zadaniowych do głównej gałęzi `master` przy użyciu flagi `--no-ff` (dzięki czemu struktura gałęzi jest w pełni widoczna w historii).

### Kroki do wykonania:
1. Upewnij się, że masz zainstalowany program Git.
2. Kliknij dwukrotnie plik **`setup_git.bat`** bezpośrednio w folderze projektu lub uruchom go z wiersza poleceń:
   ```cmd
   setup_git.bat
   ```
3. Po pomyślnym wykonaniu skryptu, Twoje lokalne repozytorium Git będzie gotowe ze wszystkimi gałęziami!
4. Zaloguj się na swojego GitHub i utwórz puste repozytorium.
5. Połącz lokalne repozytorium ze swoim zdalnym na GitHub:
   ```bash
   git remote add origin <LINK_DO_TWOJEGO_REPOZYTORIUM_GITHUB>
   ```
6. Wyślij wszystkie gałęzie i historię na GitHub jednym poleceniem:
   ```bash
   git push --all origin
   ```

---

## 🤖 GitHub Actions (Budowanie .exe)
W pliku `.github/workflows/naszaNazwaWorkflow.yml` skonfigurowany jest przepływ pracy, który automatycznie buduje skompilowane wersje `.exe` dla systemów Windows przy użyciu `PyInstaller`.

**Przepływ uruchamia się:**
- Automatycznie przy każdym pushu na gałąź `master` lub `main`.
- Raz w tygodniu (w niedziele o 00:00).
- Ręcznie z poziomu zakładki *Actions* w GitHub.

Po zakończeniu budowania, gotowe pliki `.exe` (zarówno konsolowy, jak i graficzny bez konsoli) są zapisywane jako **Artifacts** w podsumowaniu uruchomienia workflow na GitHub, skąd można je bezpośrednio pobrać.
