# SPEC.md: Notes Planner (version 1)

## 1. Goal
A clean notes app like Google Keep. Each note is called a "task". Any task can have its own stages.
The bigger goal is to learn Git, GitHub, GitHub Actions and VS Code.

## 2. Users
* Now: one user, no login.
* Later: small teams. So every task stores a user_id from day one.

## 3. Features and "done when" checks
| No | Feature | Done when |
|----|---------|-----------|
| 1 | Tasks | I can create, see, edit and delete a task. It is still there after a restart. |
| 2 | Color | I can pick a color and the grid card shows it. |
| 3 | Checklist | I can add, tick, edit and remove items. |
| 4 | Links | I can add, open and remove links on a task. |
| 5 | Stages | "Add stages" turns them on. The rules in section 4 work. |
| 6 | Drag and drop | I drag the task to another column and it stays there after a refresh. |
| 7 | Tests | pytest passes on my PC and in GitHub Actions. |
| 8 | Images | I can add a picture and see it on the task. |
| 9 | Release | Tag v1.0 and a GitHub release exist. |

## 4. Stage rules
* Stages are off by default.
* "Add stages" creates To do (first) and Done (last).
* To do and Done are fixed. They cannot be renamed or deleted.
* I can add up to 3 middle stages. Max 5 in total.
* Middle stages can be renamed or deleted.
* A task with stages opens as a mini board.
* The grid card shows a tag with the current stage.

## 5. Screens
1. Grid: cards in a grid, light theme.
2. Task without stages: title, text, checklist, links, color.
3. Task with stages: mini board with 2 to 5 columns. The task card sits in its current column.

## 6. Data (draft)
| Table | Fields |
|-------|--------|
| Task | id, user_id, title, description, color, pinned, has_stages, stage_id |
| Stage | id, task_id, name, position |
| ChecklistItem | id, task_id, text, done |
| Link | id, task_id, url |

Image fields will be decided in step 7.

## 7. API (draft)
Tasks: list, create, update, delete. Stages: add, rename, delete. Move a task to a stage.
Exact URLs are decided in each step.

## 8. Tech
Windows, VS Code, Python Flask, SQLite, HTML, plain JavaScript, pytest, Git, GitHub, GitHub Actions.

## 9. Not in version 1
Login, teams, dark mode, reminders, labels, archive, touch drag on phones.

## 10. Agreed points
| Point | Decision |
|-------|----------|
| Where does a task start after "Add stages"? | To do |
| A middle stage with the task in it is deleted | Task moves to To do |
| Can stages be turned off again? | Not in version 1 |
| Pin a task | Keep it, build in step 2 |
