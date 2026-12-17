const quoteText = document.querySelector("#quote-text");
const quoteAuthor = document.querySelector("#quote-author");
const newQuoteButton = document.querySelector("#new-quote");
const copyQuoteButton = document.querySelector("#copy-quote");
const historyList = document.querySelector("#history-list");
const historyCount = document.querySelector("#history-count");
const status = document.querySelector("#status");
const quoteCard = document.querySelector(".quote-card");

async function fetchQuote() {
  newQuoteButton.disabled = true;
  quoteCard.classList.add("is-loading");
  status.textContent = "";

  try {
    const response = await fetch("/api/quote");
    if (!response.ok) throw new Error("Request failed");

    const data = await response.json();
    if (data.quote) {
      quoteText.textContent = data.quote.text || data.quote.quote;
      quoteAuthor.textContent = `— ${data.quote.author}`;
    }
    renderHistory(data.history || []);

    if (data.error) {
      status.textContent = data.error;
    }
  } catch (error) {
    status.textContent = "We couldn't reach the quote service. Please try again.";
  } finally {
    newQuoteButton.disabled = false;
    quoteCard.classList.remove("is-loading");
  }
}

function renderHistory(items) {
  historyCount.textContent = `${items.length} saved`;

  if (!items.length) {
    historyList.innerHTML = '<p class="empty-state">Your quote history will appear here.</p>';
    return;
  }

  historyList.innerHTML = items
    .map(
      (item) => `
        <article class="history-item">
          <blockquote>${escapeHtml(item.text)}</blockquote>
          <span class="author">— ${escapeHtml(item.author)}</span>
        </article>
      `
    )
    .join("");
}

function escapeHtml(value) {
  const element = document.createElement("div");
  element.textContent = value || "";
  return element.innerHTML;
}

async function copyQuote() {
  const text = `${quoteText.textContent} ${quoteAuthor.textContent}`;

  try {
    await navigator.clipboard.writeText(text);
    status.textContent = "Quote copied!";
  } catch (error) {
    status.textContent = "Could not copy the quote.";
  }
}

newQuoteButton.addEventListener("click", fetchQuote);
copyQuoteButton.addEventListener("click", copyQuote);
fetchQuote();
