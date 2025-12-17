// ===================================
// DARK MODE TOGGLE FUNCTIONALITY
// ===================================
const themeToggle = document.getElementById('themeToggle');
const themeIcon = document.getElementById('themeIcon');
const html = document.documentElement;

// Load saved theme preference or default to light
const currentTheme = localStorage.getItem('theme') || 'light';
html.setAttribute('data-theme', currentTheme);
updateThemeIcon(currentTheme);

themeToggle.addEventListener('click', () => {
  const currentTheme = html.getAttribute('data-theme');
  const newTheme = currentTheme === 'light' ? 'dark' : 'light';

  html.setAttribute('data-theme', newTheme);
  localStorage.setItem('theme', newTheme);
  updateThemeIcon(newTheme);
});

function updateThemeIcon(theme) {
  if (theme === 'dark') {
    themeIcon.className = 'fas fa-sun';
  } else {
    themeIcon.className = 'fas fa-moon';
  }
}

// ===================================
// SCROLL ANIMATION FOR CARDS
// ===================================
const observerOptions = {
  threshold: 0.1,
  rootMargin: '0px 0px -100px 0px'
};

const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry, index) => {
    if (entry.isIntersecting) {
      setTimeout(() => {
        entry.target.classList.add('animate');
      }, index * 150); // Stagger animation
      observer.unobserve(entry.target);
    }
  });
}, observerOptions);

// Observe all info cards
document.querySelectorAll('.info-card').forEach(card => {
  observer.observe(card);
});

// ===================================
// SMOOTH SCROLLING FOR NAVIGATION
// ===================================
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
  anchor.addEventListener('click', function (e) {
    e.preventDefault();
    const target = document.querySelector(this.getAttribute('href'));
    if (target) {
      target.scrollIntoView({
        behavior: 'smooth',
        block: 'start'
      });
    }
  });
});

// ===================================
// NAVBAR COLLAPSE ON MOBILE CLICK
// ===================================
document.querySelectorAll('.nav-link').forEach(link => {
  link.addEventListener('click', () => {
    const navbarCollapse = document.querySelector('.navbar-collapse');
    if (navbarCollapse.classList.contains('show')) {
      const bsCollapse = new bootstrap.Collapse(navbarCollapse);
      bsCollapse.hide();
    }
  });
});
// ===================================
// DYNAMIC EXPLANATION UPDATE FOR FUZZY SUGENO
// ===================================

// Fungsi hitung derajat keanggotaan
function fuzzyMembership(temp, hum) {
  // Suhu (20–40)
  let cold = temp <= 25 ? 1 : temp >= 30 ? 0 : (30 - temp) / 5;
  let medium = temp <= 25 ? 0 : temp <= 30 ? (temp - 25) / 5 : temp <= 35 ? (35 - temp) / 5 : 0;
  let hot = temp <= 30 ? 0 : temp >= 35 ? 1 : (temp - 30) / 5;

  // Kelembapan (30–100)
  let humid = hum <= 50 ? 1 : hum >= 70 ? 0 : (70 - hum) / 20;
  let normal = hum <= 50 ? 0 : hum <= 70 ? (hum - 50) / 20 : hum <= 90 ? (90 - hum) / 20 : 0;
  let dry = hum <= 70 ? 0 : hum >= 90 ? 1 : (hum - 70) / 20;

  return { cold, medium, hot, humid, normal, dry };
}

// Fungsi hitung Sugeno dan tampilkan penjelasan
function updateExplanation(temp, hum) {
  const m = fuzzyMembership(temp, hum);

  // Hitung bobot tiap rule
  const w1 = Math.min(m.cold, m.humid);
  const w2 = Math.min(m.medium, m.normal);
  const w3 = Math.min(m.hot, m.dry);

  // Output tiap rule
  const z1 = 40, z2 = 60, z3 = 80;
  const totalW = w1 + w2 + w3;
  const z = totalW === 0 ? 0 : ((w1 * z1) + (w2 * z2) + (w3 * z3)) / totalW;

  // Buat HTML penjelasan dinamis
  const explanationHTML = `
    <h5>Input Saat Ini:</h5>
    <p>Suhu = <strong>${temp.toFixed(1)}°C</strong>, Kelembapan = <strong>${hum.toFixed(1)}%</strong></p>

    <h5>1️⃣ Derajat Keanggotaan:</h5>
    <ul>
      <li>Suhu → Dingin: ${m.cold.toFixed(2)}, Sedang: ${m.medium.toFixed(2)}, Panas: ${m.hot.toFixed(2)}</li>
      <li>Kelembapan → Lembab: ${m.humid.toFixed(2)}, Normal: ${m.normal.toFixed(2)}, Kering: ${m.dry.toFixed(2)}</li>
    </ul>

    <h5>2️⃣ Bobot Aturan (min operator):</h5>
    <ul>
      <li>w₁ = min(Dingin, Lembab) = ${w1.toFixed(2)}</li>
      <li>w₂ = min(Sedang, Normal) = ${w2.toFixed(2)}</li>
      <li>w₃ = min(Panas, Kering) = ${w3.toFixed(2)}</li>
    </ul>

    <h5>3️⃣ Perhitungan Sugeno:</h5>
    <p>
      z = (Σ wᵢ·zᵢ) / (Σ wᵢ) = 
      (${w1.toFixed(2)}×40 + ${w2.toFixed(2)}×60 + ${w3.toFixed(2)}×80) / 
      (${w1.toFixed(2)} + ${w2.toFixed(2)} + ${w3.toFixed(2)}) = 
      <strong>${z.toFixed(2)}</strong>
    </p>

    <p class="mt-3 text-success fw-bold">
      🔹 Hasil Akhir: Kecepatan Kipas = ${z.toFixed(1)}%
    </p>
  `;

  document.getElementById("dynamicExplanation").innerHTML = explanationHTML;
}

// Event listener agar update otomatis saat input berubah
document.addEventListener("DOMContentLoaded", () => {
  const tempInput = document.getElementById("temperatureInput");
  const humInput = document.getElementById("humidityInput");

  if (tempInput && humInput) {
    tempInput.addEventListener("input", () => {
      updateExplanation(parseFloat(tempInput.value), parseFloat(humInput.value));
    });
    humInput.addEventListener("input", () => {
      updateExplanation(parseFloat(tempInput.value), parseFloat(humInput.value));
    });

    // Jalankan pertama kali
    updateExplanation(parseFloat(tempInput.value), parseFloat(humInput.value));
  }
});

// ===================================
// SPLASH SCREEN LOGIC
// ===================================
window.addEventListener('load', () => {
  const splash = document.getElementById('splash-screen');
  const hasSeenSplash = sessionStorage.getItem('hasSeenSplash');

  if (!hasSeenSplash) {
    // Show splash for 3 seconds on first visit
    setTimeout(() => {
      splash.classList.add('hidden');
      sessionStorage.setItem('hasSeenSplash', 'true');
      // Remove from DOM after transition to free resources
      setTimeout(() => {
        splash.style.display = 'none';
      }, 800);
    }, 2500);
  } else {
    // Hide immediately if already seen in this session
    splash.style.display = 'none';
  }
});
