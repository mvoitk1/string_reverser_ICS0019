const tableBody = document.querySelector("#cafes-table");
const message = document.querySelector("#message");
const cafeForm = document.querySelector("#cafe-form");
const formTitle = document.querySelector("#form-title");

let currentCafes = [];

function setMessage(text, isError = false) {
    message.textContent = text;
    message.className = isError ? "error" : "";
}

async function requestJson(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        const text = data.error || JSON.stringify(data.errors || data);
        throw new Error(text);
    }

    return data;
}

function renderCafes(cafes) {
    currentCafes = cafes;
    tableBody.innerHTML = "";

    if (cafes.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="6">Selle ajavahemiku jaoks tulemusi ei leitud.</td></tr>';
        return;
    }

    for (const cafe of cafes) {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${cafe.id}</td>
            <td>${cafe.name}</td>
            <td>${cafe.location}</td>
            <td>${cafe.provider}</td>
            <td>${cafe.time_open}-${cafe.time_closed}</td>
            <td class="row-actions">
                <button type="button" data-action="edit" data-id="${cafe.id}">Muuda</button>
                <button type="button" data-action="delete" data-id="${cafe.id}">Kustuta</button>
            </td>
        `;
        tableBody.append(row);
    }
}

async function loadAllCafes() {
    try {
        const cafes = await requestJson("/api/kohvikud");
        renderCafes(cafes);
        setMessage(`Kuvatud ${cafes.length} söögikohta.`);
    } catch (error) {
        setMessage(error.message, true);
    }
}

function resetForm() {
    cafeForm.reset();
    document.querySelector("#cafe-id").value = "";
    formTitle.textContent = "Lisa söögikoht";
}

cafeForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const cafeId = document.querySelector("#cafe-id").value;
    const payload = {
        name: document.querySelector("#name").value,
        location: document.querySelector("#location").value,
        provider: document.querySelector("#provider").value,
        time_open: document.querySelector("#time-open").value,
        time_closed: document.querySelector("#time-closed").value,
    };

    const url = cafeId ? `/api/kohvikud/${cafeId}` : "/api/kohvikud";
    const method = cafeId ? "PUT" : "POST";

    try {
        await requestJson(url, {
            method,
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload),
        });
        resetForm();
        await loadAllCafes();
        setMessage(cafeId ? "Söögikoht muudetud." : "Söögikoht lisatud.");
    } catch (error) {
        setMessage(error.message, true);
    }
});

document.querySelector("#filter-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const from = document.querySelector("#filter-from").value;
    const to = document.querySelector("#filter-to").value;

    try {
        const cafes = await requestJson(`/api/kohvikud/open?from=${from}&to=${to}`);
        renderCafes(cafes);
        setMessage(`Ajavahemikus ${from}-${to} on avatud ${cafes.length} söögikohta.`);
    } catch (error) {
        setMessage(error.message, true);
    }
});

tableBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button");
    if (!button) {
        return;
    }

    const cafeId = Number(button.dataset.id);
    const cafe = currentCafes.find((item) => item.id === cafeId);

    if (button.dataset.action === "edit" && cafe) {
        document.querySelector("#cafe-id").value = cafe.id;
        document.querySelector("#name").value = cafe.name;
        document.querySelector("#location").value = cafe.location;
        document.querySelector("#provider").value = cafe.provider;
        document.querySelector("#time-open").value = cafe.time_open;
        document.querySelector("#time-closed").value = cafe.time_closed;
        formTitle.textContent = `Muuda: ${cafe.name}`;
    }

    if (button.dataset.action === "delete") {
        try {
            await requestJson(`/api/kohvikud/${cafeId}`, {method: "DELETE"});
            await loadAllCafes();
            resetForm();
            setMessage("Söögikoht kustutatud.");
        } catch (error) {
            setMessage(error.message, true);
        }
    }
});

document.querySelector("#show-all").addEventListener("click", loadAllCafes);
document.querySelector("#cancel-edit").addEventListener("click", resetForm);

loadAllCafes();
