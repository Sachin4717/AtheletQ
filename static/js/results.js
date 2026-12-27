const $ = (id) => document.getElementById(id);
const read = (id) => JSON.parse($(id).textContent);
const poses = read("poses");
const bones = [[11, 12], [11, 13], [13, 15], [12, 14], [14, 16], [11, 23], [12, 24], [23, 24], [23, 25], [25, 27], [24, 26], [26, 28]];
const mine = $("mine");
const overlay = $("skeleton");

// Where the picture sits inside a letterboxed (object-fit: contain) video.
function fit(video, width, height) {
  const scale = Math.min(width / video.videoWidth, height / video.videoHeight);
  const w = video.videoWidth * scale;
  const h = video.videoHeight * scale;
  return [(width - w) / 2, (height - h) / 2, w, h];
}

function draw() {
  overlay.width = overlay.clientWidth;
  overlay.height = overlay.clientHeight;
  if (mine.videoWidth && poses.length) {
    const now = mine.currentTime;
    const [, points] = poses.reduce((best, f) => (Math.abs(f[0] - now) < Math.abs(best[0] - now) ? f : best));
    const [x, y, w, h] = fit(mine, overlay.width, overlay.height);
    const context = overlay.getContext("2d");
    context.strokeStyle = "#4ade80";
    context.lineWidth = 3;
    bones.forEach(([a, b]) => {
      if (!points[a]?.[2] || !points[b]?.[2]) return;
      context.beginPath();
      context.moveTo(x + points[a][0] * w, y + points[a][1] * h);
      context.lineTo(x + points[b][0] * w, y + points[b][1] * h);
      context.stroke();
    });
  }
  requestAnimationFrame(draw);
}
draw();

mine.onerror = () => $("video-note").classList.remove("d-none");
if (mine.error) mine.onerror();

$("skeleton-toggle").onclick = (event) => {
  const hidden = overlay.classList.toggle("invisible");
  event.target.classList.toggle("btn-teal", !hidden);
  event.target.classList.toggle("btn-secondary", hidden);
  event.target.setAttribute("aria-pressed", !hidden);
};

$("download").onclick = async () => {
  const button = $("download");
  const name = $("name").value.trim();
  button.disabled = true;
  button.textContent = "Generating...";
  $("athlete").textContent = name || "N/A";
  $("print-header").classList.remove("d-none");
  try {
    const canvas = await html2canvas($("report"), {
      scale: 1.5,
      backgroundColor: "#111827",
      windowWidth: 1400,
      // html2canvas cannot draw <video>, so swap in the current frame.
      onclone: (copy) => {
        const originals = document.querySelectorAll("video");
        copy.querySelectorAll("video").forEach((video, i) => {
          const source = originals[i];
          const frame = copy.createElement("canvas");
          frame.width = source.clientWidth;
          frame.height = source.clientHeight;
          frame.style.width = frame.style.height = "100%";
          if (source.videoWidth) frame.getContext("2d").drawImage(source, ...fit(source, frame.width, frame.height));
          video.replaceWith(frame);
        });
      },
    });
    const pdf = new jspdf.jsPDF({ unit: "mm", format: "a4" });
    const width = pdf.internal.pageSize.getWidth();
    const pageHeight = pdf.internal.pageSize.getHeight();
    const height = (canvas.height * width) / canvas.width;
    const image = canvas.toDataURL("image/jpeg", 0.9);
    for (let top = 0; top < height; top += pageHeight) {
      if (top) pdf.addPage();
      pdf.addImage(image, "JPEG", 0, -top, width, height);
    }
    pdf.save(name ? `SkillLens_Report_${name.replace(/\s/g, "_")}.pdf` : "SkillLens_Report.pdf");
  } catch (error) {
    console.error(error);
    alert("Could not create the report. Please try again.");
  } finally {
    $("print-header").classList.add("d-none");
    button.disabled = false;
    button.textContent = "Download Report";
  }
};

const progress = read("progress");
new Chart($("chart"), {
  type: "line",
  data: {
    labels: progress.labels,
    datasets: [{ label: "Total Score", data: progress.scores, borderColor: "#4ade80", tension: 0.3 }],
  },
  options: { maintainAspectRatio: false, scales: { y: { min: 0, max: 100 } } },
});
