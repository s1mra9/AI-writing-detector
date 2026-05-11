document.getElementById("analyze-btn").addEventListener("click", async () => {
    const text = document.getElementById("text-input").value;

    // Prevent empty submissions
    if (text.trim() === "") {
        alert("Please enter text before analyzing.");
        return;
    }

    const response = await fetch("/analyze", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ text })
    });

    const textInput = document.getElementById("text-input");

    textInput.addEventListener("input", () => {
        const text = textInput.value;


        // Character count
        document.getElementById("char-count").textContent = text.length;

        // Word count
        const words = text.trim() === ""
            ? 0
            : text.trim().split(/\s+/).length;

        document.getElementById("word-count").textContent = words;
    });

    const data = await response.json();

    document.getElementById("ai-vocab-count").textContent =
        data.ai_vocabulary.count;
    document.getElementById("ai-score").textContent = data.ai_score + "%";
    document.getElementById("avg-length").textContent = data.features.avg_sentence_length;
    document.getElementById("vocab-diversity").textContent = data.features.vocab_diversity;
    document.getElementById("repetition").textContent = data.features.repetition;
    document.getElementById("variation").textContent = data.features.variation;
        const reasonsList = document.getElementById("reasons-list");
        reasonsList.innerHTML = "";

        data.reasons.forEach(reason => {
            const li = document.createElement("li");
            li.textContent = reason;
            reasonsList.appendChild(li);
    });
});