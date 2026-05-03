const source_input = document.getElementById("source-input");
const source_btn = document.getElementById("source-btn");
const video = document.getElementById("video");

setTimeout(function () {
  removeEltsByClass("loader");
}, 3000); // 3000 — это 3 секунды

function removeEltsByClass(className) {
  const elements = document.getElementsByClassName(className);
  while (elements.length) {
    elements[0].remove();
  }
}

setTimeout(function () {
  const gif_containers = document.getElementsByClassName("gif-container");
  [...gif_containers].forEach((parent) => {
    let gif_el = document.createElement("video");
    const gifPath = parent.getAttribute("gif-url");
    gif_el.src = gifPath;
    gif_el.autoplay = true;
    gif_el.loop = true;
    gif_el.muted = true;

    gif_el.classList.add("gif-element");
    parent.appendChild(gif_el);
    parent.style.overflow = "";
  });
}, 4000);

source_btn.addEventListener("click", () => {
  const input = source_input.value;
  source_input.value = "";
  const regExp =
    /^.*(youtu.be\/|v\/|u\/\w\/|embed\/|watch\?v=|\&v=)([^#\&\?]*).*/;
  const match = input.match(regExp);

  if (match && match[2].length === 11) {
    const videoId = match[2];
    const newSrc = `https://www.youtube.com/embed/${videoId}`;

    video.src = newSrc;
  } else {
    alert("Пожалуйста, введите корректную ссылку на YouTube");
  }
});
