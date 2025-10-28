// Read JSON data safely from the HTML block
const chartElement = document.getElementById("chart-data");
let chartData = { labels: [], study: [], focus: [] };

if (chartElement) {
  try {
    chartData = JSON.parse(chartElement.textContent);
  } catch (err) {
    console.error("Error parsing chart data:", err);
  }
}

// Render the study/focus chart
if (chartData.labels.length > 0) {
  const ctx = document.createElement("canvas");
  document.querySelector(".container").appendChild(ctx);

  new Chart(ctx, {
    type: "line",
    data: {
      labels: chartData.labels,
      datasets: [
        {
          label: "Study Minutes",
          data: chartData.study,
          borderWidth: 2,
          borderColor: "#4a90e2",
          fill: false
        },
        {
          label: "Focus Score",
          data: chartData.focus,
          borderWidth: 2,
          borderColor: "#f39c12",
          fill: false
        }
      ]
    },
    options: {
      responsive: true,
      scales: {
        y: { beginAtZero: true }
      }
    }
  });
}
