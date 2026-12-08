const grid = document.getElementById("grid");
const popup = document.getElementById("popup");
const form = document.getElementById("task-form");
const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const deleteButton = document.getElementById("delete");
const pinButton = document.getElementById("pin");
const swatches = document.querySelectorAll(".swatch");
const checklistBox = document.getElementById("checklist");
const checklistNote = document.getElementById("checklist-note");
const itemList = document.getElementById("items");
const newItemInput = document.getElementById("new-item");

let currentId = null;
let currentColor = "white";
let currentPinned = false;
let currentItems = [];

function pickColor(color) {
  currentColor = color;
  swatches.forEach((s) => s.classList.toggle("picked", s.dataset.color === color));
}

function setPin(value) {
  currentPinned = value;
  pinButton.textContent = value ? "Unpin" : "Pin";
  pinButton.classList.toggle("on", value);
}

function sendJson(url, method, data) {
  return fetch(url, {
    method: method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

async function loadTasks() {
  const response = await fetch("/api/tasks");
  const tasks = await response.json();
  grid.replaceChildren(...tasks.map(makeCard));
}

function makeCard(task) {
  const card = document.createElement("article");
  card.className = "card " + task.color;
  const title = document.createElement("h2");
  title.textContent = (task.pinned ? "📌 " : "") + task.title;
  const text = document.createElement("p");
  text.textContent = task.description;
  const list = document.createElement("ul");
  list.className = "card-items";
  for (const item of task.checklist.slice(0, 4)) {
    const line = document.createElement("li");
    line.textContent = (item.done ? "☑ " : "☐ ") + item.text;
    if (item.done) line.className = "done";
    list.append(line);
  }
  card.append(title, text, list);
  card.addEventListener("click", () => openPopup(task));
  return card;
}

function openPopup(task) {
  currentId = task ? task.id : null;
  titleInput.value = task ? task.title : "";
  descriptionInput.value = task ? task.description : "";
  deleteButton.hidden = !task;
  pickColor(task ? task.color : "white");
  setPin(task ? task.pinned === 1 : false);
  currentItems = task ? task.checklist : [];
  checklistBox.hidden = !task;
  checklistNote.hidden = Boolean(task);
  newItemInput.value = "";
  showChecklist();
  popup.showModal();
}

function showChecklist() {
  itemList.replaceChildren(...currentItems.map(makeItemRow));
}

function makeItemRow(item) {
  const row = document.createElement("li");
  if (item.done) row.className = "done";
  const box = document.createElement("input");
  box.type = "checkbox";
  box.checked = item.done === 1;
  box.addEventListener("change", () => updateItem(item, { done: box.checked }));
  const text = document.createElement("input");
  text.type = "text";
  text.value = item.text;
  text.addEventListener("change", () => updateItem(item, { text: text.value }));
  const remove = document.createElement("button");
  remove.type = "button";
  remove.textContent = "×";
  remove.title = "Remove item";
  remove.addEventListener("click", () => removeItem(item));
  row.append(box, text, remove);
  return row;
}

async function addItem() {
  const text = newItemInput.value.trim();
  if (!text) return;
  const response = await sendJson(`/api/tasks/${currentId}/checklist`, "POST", { text: text });
  if (!response.ok) {
    alert("Could not add item.");
    return;
  }
  currentItems.push(await response.json());
  newItemInput.value = "";
  showChecklist();
  loadTasks();
}

async function updateItem(item, changes) {
  const response = await sendJson(`/api/checklist/${item.id}`, "PUT", changes);
  if (!response.ok) {
    alert("Could not update item. Item text cannot be empty.");
    showChecklist();
    return;
  }
  Object.assign(item, await response.json());
  showChecklist();
  loadTasks();
}

async function removeItem(item) {
  const response = await fetch(`/api/checklist/${item.id}`, { method: "DELETE" });
  if (!response.ok) {
    alert("Could not remove item.");
    return;
  }
  currentItems.splice(currentItems.indexOf(item), 1);
  showChecklist();
  loadTasks();
}

async function saveTask(event) {
  event.preventDefault();
  const response = await sendJson(currentId ? `/api/tasks/${currentId}` : "/api/tasks", currentId ? "PUT" : "POST", {
    title: titleInput.value,
    description: descriptionInput.value,
    color: currentColor,
    pinned: currentPinned,
  });
  if (!response.ok) {
    alert("Could not save. Please add a title.");
    return;
  }
  popup.close();
  loadTasks();
}

async function deleteTask() {
  if (!confirm("Delete this task?")) return;
  const response = await fetch(`/api/tasks/${currentId}`, { method: "DELETE" });
  if (!response.ok) {
    alert("Could not delete.");
    return;
  }
  popup.close();
  loadTasks();
}

document.getElementById("new-task").addEventListener("click", () => openPopup(null));
document.getElementById("close").addEventListener("click", () => popup.close());
document.getElementById("add-item").addEventListener("click", addItem);
deleteButton.addEventListener("click", deleteTask);
form.addEventListener("submit", saveTask);
swatches.forEach((s) => s.addEventListener("click", () => pickColor(s.dataset.color)));
pinButton.addEventListener("click", () => setPin(!currentPinned));

newItemInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    event.preventDefault();
    addItem();
  }
});

itemList.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    event.preventDefault();
    event.target.blur();
  }
});

loadTasks();