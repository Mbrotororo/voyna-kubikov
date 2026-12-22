# Война кубиков

Закрытый проект игры для Roblox. Имя рабочее.

- [PLAN.md](PLAN.md): что за игра и что в ней будет
- [RESUME.md](RESUME.md): что готово и как запускать
- [CLAUDE.md](CLAUDE.md): кто что делает и правила работы вдвоём

## Как подключиться другу
1. Прими приглашение в репозиторий: оно придёт на почту от GitHub, или открой страницу репозитория и нажми Accept.
2. Поставь, если ещё нет: [Git](https://git-scm.com/download/win), [Python 3](https://www.python.org/downloads/) и Roblox Studio.
3. Открой Claude Code и напиши ему, вставив эту строчку:

   > Склонируй https://github.com/Mbrotororo/voyna-kubikov , прочитай CLAUDE.md, PLAN.md и RESUME.md и запусти игру по инструкции «Первый запуск». Моя часть: физика, карты, погода и режимы.

4. В Roblox Studio включи сервер MCP: окно Assistant, три точки, Manage MCP Servers, Enable Studio as MCP server. Без этого Claude не сможет заливать код в Studio.

## Первый запуск
Команды для Git Bash из папки проекта:
```bash
cp place/start.rbxlx place/new.rbxlx      # своя копия места, открыть её в Studio
cd tools/studio
python -I find_studio.py --new            # найти окно Studio
./lua.sh materials.luau Edit              # материалы из кубиков
./lua.sh setup.luau Edit                  # земля, свет, точка появления
python sync.py --all                      # залить весь код
./go.sh                                   # запустить игру, показать ошибки
```
Дальше после каждой правки достаточно `./go.sh`.
