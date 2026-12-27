const $ = (id) => document.getElementById(id);
const messages = [
  "Initializing AI analysis engine...", "Processing video frames...",
  "Detecting body landmarks with pose estimation...", "Calculating joint angles...",
  "Comparing with reference performance...", "Assessing injury risks...",
  "Creating your training and diet plan...", "Finalizing your report...",
];
let video, stream, recorder, ticker;

function show(id) {
  document.querySelectorAll(".view").forEach((view) => view.classList.toggle("d-none", view.id !== id));
}

function choose(file) {
  video = file;
  $("chosen").textContent = `${$("id_sport").value}: ${file.name}`;
  $("error").classList.add("d-none");
  show("details");
}

function closeCamera() {
  clearInterval(ticker);
  if (recorder?.state === "recording") {
    recorder.onstop = null;
    recorder.stop();
  }
  stream?.getTracks().forEach((track) => track.stop());
  stream = null;
}

$("upload").onclick = () => $("file").click();
$("file").onchange = (event) => {
  if (event.target.files[0]) choose(event.target.files[0]);
  event.target.value = "";
};

$("record").onclick = async () => {
  show("recorder");
  $("camera-error").classList.add("d-none");
  $("timer").classList.add("d-none");
  $("toggle").textContent = "Start Recording";
  $("toggle").disabled = true;
  try {
    const opened = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 1280 }, height: { ideal: 720 } },
    });
    if ($("recorder").classList.contains("d-none")) {
      opened.getTracks().forEach((track) => track.stop());
      return;
    }
    stream = opened;
    $("camera").srcObject = stream;
    $("toggle").disabled = false;
  } catch {
    $("camera-error").textContent = "Unable to access webcam. Please check your permissions.";
    $("camera-error").classList.remove("d-none");
  }
};

$("toggle").onclick = () => {
  if (recorder?.state === "recording") {
    $("toggle").disabled = true;
    recorder.stop();
    return;
  }
  const chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = (event) => chunks.push(event.data);
  recorder.onstop = () => {
    const type = recorder.mimeType.split(";")[0] || "video/webm";
    closeCamera();
    choose(new File(chunks, `recording.${type.includes("mp4") ? "mp4" : "webm"}`, { type }));
  };
  recorder.start();
  let seconds = 0;
  $("timer").textContent = "00:00";
  $("timer").classList.remove("d-none");
  ticker = setInterval(() => {
    seconds += 1;
    $("timer").textContent = `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;
    if (seconds >= 60) $("toggle").click();
  }, 1000);
  $("toggle").textContent = "Stop & Analyze";
};

$("cancel").onclick = () => { closeCamera(); show("start"); };
$("back").onclick = () => show("start");

$("profile").onsubmit = async (event) => {
  event.preventDefault();
  const body = new FormData($("profile"));
  body.append("video", video);
  show("loading");
  let step = 0;
  const advance = () => {
    $("message").textContent = messages[step];
    $("bar").style.width = `${((step + 1) / messages.length) * 100}%`;
    step = Math.min(step + 1, messages.length - 1);
  };
  advance();
  const timer = setInterval(advance, 800);
  try {
    const response = await fetch("/api/analyze/", {
      method: "POST",
      body,
      headers: { "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]").value },
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || "The server could not analyze this video.");
    location.href = data.url;
  } catch (error) {
    show("details");
    $("error").textContent = error.message;
    $("error").classList.remove("d-none");
  } finally {
    clearInterval(timer);
  }
};

window.addEventListener("pageshow", (event) => { if (event.persisted) show("start"); });
