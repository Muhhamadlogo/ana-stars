// script.js
async function updateRate() {
  try {
    const response = await fetch('https://cbu.uz/uz/arkhiv-kursov-valyut/json/');
    const data = await response.json();
    const usd = data.find(c => c.code === '840');
    if (usd) {
      const rate = usd.rate;
      document.getElementById('rate').innerText = `1 USD = ${rate.toLocaleString()} UZS`;
      window.CURRENT_RATE = rate;
    }
  } catch (e) {
    document.getElementById('rate').innerText = 'Курс недоступен';
  }
}

function calculate() {
  const usd = parseFloat(document.getElementById('usd').value) || 0;
  const uzs = usd * (window.CURRENT_RATE || 0);
  document.getElementById('result').innerText = `${usd} USD = ${uzs.toLocaleString()} UZS`;
}

// Обновляем каждые 5 минут
updateRate();
setInterval(updateRate, 300000);