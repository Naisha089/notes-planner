const grid = document.getElementById("grid");
const popup = document.getElementById("popup");
const form = document.getElementById("task-form");
const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const deleteButton = document.getElementById("delete");

let currentId = null;
let currentColor = "white";
let currentPinned = false;
const pinButton = document.getElementById("pin");

function setPin(value) {
  currentPinned = value;
  pinButton.textContent = value ? "Unpin" : "Pin";
  pinButton.classList.toggle("on", value);
}

const swatches = document.querySelectorAll(".swatch");

function pickColor(color) {
  currentColor = color;
  swatches.forEach((s) => s.classList.toggle("picked", s.dataset.color === color));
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
  card.append(title, text);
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
  popup.showModal();
}


async function saveTask(event) {
  event.preventDefault();
  const response = await fetch(currentId ? `/api/tasks/${currentId}` : "/api/tasks", {
    method: currentId ? "PUT" : "POST",
    headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
      title: titleInput.value,
      description: descriptionInput.value,
      color: currentColor,
      pinned: currentPinned,
    }),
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
deleteButton.addEventListener("click", deleteTask);
form.addEventListener("submit", saveTask);


swatches.forEach((s) => s.addEventListener("click", () => pickColor(s.dataset.color)));
pinButton.addEventListener("click", () => setPin(!currentPinned));
loadTasks();