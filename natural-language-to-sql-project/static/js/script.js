function formatResult(result) {
    if (!result) {
        return "No result returned.";
    }

    if (result.error) {
        return `<div class="error">Error: ${result.error}</div>`;
    }

    if (!result.columns || result.columns.length === 0) {
        return `<div>${result.count} row(s) returned.</div>`;
    }

    const headerRow = result.columns
        .map((column) => `<th>${column}</th>`)
        .join("");

    const bodyRows = result.rows
        .map(
            (row) => `
                <tr>
                    ${row.map((cell) => `<td>${cell}</td>`).join("")}
                </tr>`
        )
        .join("");

    return `
        <table>
            <thead>
                <tr>${headerRow}</tr>
            </thead>
            <tbody>${bodyRows}</tbody>
        </table>
        <div class="count">${result.count} row(s) returned.</div>
    `;
}

async function generateQuery() {
    const question = document.getElementById("question").value.trim();
    const sqlBox = document.getElementById("sql-box");
    const resultBox = document.getElementById("result-box");

    if (!question) {
        sqlBox.textContent = "Please enter a question first.";
        resultBox.innerHTML = "";
        return;
    }

    const response = await fetch("/api/generate", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
    });

    const data = await response.json();
    sqlBox.textContent = data.sql;
    resultBox.innerHTML = formatResult(data.result);
}

document.getElementById("generate-button").addEventListener("click", generateQuery);
