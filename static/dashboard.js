let dashboardData = {};
let columns = [];
let editingId = null;

let charts = {};


// =====================================================
// LOAD DASHBOARD
// =====================================================

async function loadDashboard() {

    try {

        const response =
            await fetch("/api/dashboard");

        dashboardData =
            await response.json();

        columns =
            dashboardData.columns;

        displayOverview();

        displayCase1();

        displayCase2();

        displayCase3();

        loadCrimeRecords();

        loadCase4();

    }

    catch (error) {

        console.error(
            "Dashboard error:",
            error
        );

    }

}


// =====================================================
// OVERVIEW
// =====================================================

function displayOverview() {

    document.getElementById(
        "totalCrimes"
    ).textContent =
        dashboardData.totalCrimes;


    document.getElementById(
        "mostFrequentCrime"
    ).textContent =
        dashboardData.mostFrequentCrime;


    document.getElementById(
        "arrestRate"
    ).textContent =
        dashboardData.arrestRate + "%";


    document.getElementById(
        "highestCrimeMonth"
    ).textContent =
        "Month " +
        dashboardData.highestCrimeMonth;

}


// =====================================================
// CASE 1
// =====================================================

function displayCase1() {

    document.getElementById(
        "case1Rows"
    ).textContent =
        dashboardData.totalCrimes;


    document.getElementById(
        "case1Columns"
    ).textContent =
        columns.length;


    document.getElementById(
        "uniqueCrimeTypes"
    ).textContent =
        dashboardData.uniqueCrimeTypes;


    document.getElementById(
        "dateAnomalies"
    ).textContent =
        dashboardData.dateAnomalies;


    const missingTable =
        document.getElementById(
            "missingTable"
        );

    missingTable.innerHTML = "";


    for (
        const [column, data]
        of Object.entries(
            dashboardData.missingValues
        )
    ) {

        const row =
            document.createElement("tr");


        row.innerHTML = `

            <td>${column}</td>

            <td>${data.count}</td>

            <td>${data.percentage}%</td>

        `;


        missingTable.appendChild(row);

    }


    const above50 =
        document.getElementById(
            "columnsAbove50"
        );


    if (
        dashboardData.columnsAbove50.length === 0
    ) {

        above50.innerHTML =
            "<p>No columns have more than 50% missing values.</p>";

    }

    else {

        above50.innerHTML =
            dashboardData.columnsAbove50
            .map(
                column =>
                    `<span class="tag">${column}</span>`
            )
            .join("");

    }

}


// =====================================================
// CASE 2
// =====================================================

function displayCase2() {

    createChart(
        "crimeYearChart",
        "line",
        Object.keys(
            dashboardData.crimePerYear
        ),
        Object.values(
            dashboardData.crimePerYear
        ),
        "Crimes"
    );


    createChart(
        "crimeCategoryChart",
        "bar",
        Object.keys(
            dashboardData.topCategories
        ),
        Object.values(
            dashboardData.topCategories
        ),
        "Crime Count",
        {
            xLabel: "Crime Category",
            yLabel: "Number of Crimes",
            showValues: true
        }
    );


    createChart(
        "arrestYearChart",
        "line",
        Object.keys(
            dashboardData.arrestByYear
        ),
        Object.values(
            dashboardData.arrestByYear
        ),
        "Arrest Rate (%)"
    );


    createChart(
        "communityChart",
        "bar",
        Object.keys(
            dashboardData.communityAreas
        ),
        Object.values(
            dashboardData.communityAreas
        ),
        "Crime Count"
    );


    createHeatmap();

}


// =====================================================
// HEATMAP TABLE
// =====================================================

function createHeatmap() {

    const table =
        document.getElementById(
            "heatmapTable"
        );

    table.innerHTML = "";


    const data =
        dashboardData.heatmap;


    const days = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ];


    let header =
        "<tr><th>Month</th>";


    days.forEach(day => {

        header +=
            `<th>${day}</th>`;

    });


    header += "</tr>";

    table.innerHTML += header;


    Object.entries(data)
    .forEach(
        ([month, values]) => {

            let row =
                `<tr><th>${month}</th>`;


            days.forEach(day => {

                const value =
                    values[day] || 0;


                row +=
                    `<td>${value}</td>`;

            });


            row += "</tr>";

            table.innerHTML += row;

        }
    );

}


// =====================================================
// CASE 3
// =====================================================

function displayCase3() {

    createChart(
        "hourChart",
        "line",
        Object.keys(
            dashboardData.crimesByHour
        ),
        Object.values(
            dashboardData.crimesByHour
        ),
        "Crime Count"
    );


    const statistics =
        dashboardData.statistics;


    document.getElementById(
        "statistics"
    ).innerHTML = `

        <div class="stat-row">

            <strong>Mean</strong>

            <span>${statistics.mean}</span>

        </div>


        <div class="stat-row">

            <strong>Median</strong>

            <span>${statistics.median}</span>

        </div>


        <div class="stat-row">

            <strong>Standard Deviation</strong>

            <span>${statistics.std}</span>

        </div>


        <div class="stat-row">

            <strong>Q1</strong>

            <span>${statistics.q1}</span>

        </div>


        <div class="stat-row">

            <strong>Q3</strong>

            <span>${statistics.q3}</span>

        </div>


        <div class="stat-row">

            <strong>IQR</strong>

            <span>${statistics.iqr}</span>

        </div>


        <div class="stat-row">

            <strong>Lower Bound</strong>

            <span>${statistics.lower_bound}</span>

        </div>


        <div class="stat-row">

            <strong>Upper Bound</strong>

            <span>${statistics.upper_bound}</span>

        </div>

    `;


    const outliers =
        dashboardData.outliers;


    const outlierDiv =
        document.getElementById(
            "outliers"
        );


    if (
        Object.keys(outliers).length === 0
    ) {

        outlierDiv.innerHTML =
            "<p>No outlier community areas detected.</p>";

    }

    else {

        outlierDiv.innerHTML =
            Object.entries(outliers)
            .map(
                ([area, count]) => `

                    <div class="outlier">

                        Community Area:
                        <strong>${area}</strong>

                        — ${count} crimes

                    </div>

                `
            )
            .join("");

    }


    createCorrelationTable();

}


// =====================================================
// CORRELATION MATRIX
// =====================================================

function createCorrelationTable() {

    const table =
        document.getElementById(
            "correlationTable"
        );


    const data =
        dashboardData.correlation;


    const columns =
        Object.keys(data);


    table.innerHTML = "";


    let header =
        "<tr><th>Feature</th>";


    columns.forEach(
        column => {

            header +=
                `<th>${column}</th>`;

        }
    );


    header += "</tr>";

    table.innerHTML += header;


    columns.forEach(
        rowName => {

            let row =
                `<tr><th>${rowName}</th>`;


            columns.forEach(
                columnName => {

                    const value =
                        data[rowName][columnName];


                    row +=
                        `<td>${value === null ? "-" : value}</td>`;

                }
            );


            row += "</tr>";

            table.innerHTML += row;

        }
    );

}


// =====================================================
// CHART CREATION
// =====================================================

function createChart(
    canvasId,
    type,
    labels,
    values,
    label
) {

    if (charts[canvasId]) {

        charts[canvasId].destroy();

    }


    const canvas =
        document.getElementById(
            canvasId
        );


    if (!canvas) return;


    charts[canvasId] =
        new Chart(
            canvas,
            {

                type: type,

                data: {

                    labels: labels,

                    datasets: [{

                        label: label,

                        data: values,

                        borderWidth: 2,

                        tension: 0.3

                    }]

                },

                options: {

                    responsive: true,

                    maintainAspectRatio: false,

                    plugins: {

                        legend: {

                            display: true

                        }

                    }

                }

            }
        );

}


// ==========================================
// CASE 4 - MYSQL REPORTING & INTEGRATION
// ==========================================

let case4YearChart = null;
let case4CategoryChart = null;
let case4ArrestChart = null;


async function loadCase4() {

    try {

        const response = await fetch("/api/case4");

        if (!response.ok) {
            throw new Error("Failed to load Case 4 data");
        }

        const data = await response.json();

        console.log("CASE 4 DATA:", data);


        // ==========================================
        // 1. CRIME COUNT PER YEAR
        // ==========================================

        const yearlyLabels = data.yearly.map(item => item.year);

        const yearlyCounts = data.yearly.map(item => item.count);


        const yearCanvas =
            document.getElementById("case4YearChart");


        if (yearCanvas) {

            if (case4YearChart) {
                case4YearChart.destroy();
            }

            case4YearChart = new Chart(
                yearCanvas.getContext("2d"),
                {
                    type: "line",

                    data: {
                        labels: yearlyLabels,

                        datasets: [{
                            label: "Crime Count",

                            data: yearlyCounts,

                            borderWidth: 2,

                            tension: 0.3,

                            fill: false
                        }]
                    },

                    options: {
                        responsive: true,

                        maintainAspectRatio: false,

                        plugins: {
                            legend: {
                                display: true
                            }
                        },

                        scales: {
                            y: {
                                beginAtZero: true
                            }
                        }
                    }
                }
            );
        }


        // ==========================================
        // 2. TOP 5 CRIME TYPES
        // ==========================================

        const categoryLabels =
            data.top5.map(item => item.primary_type);

        const categoryPercentages =
            data.top5.map(item => item.percentage);


        const categoryCanvas =
            document.getElementById("case4CategoryChart");


        if (categoryCanvas) {

            if (case4CategoryChart) {
                case4CategoryChart.destroy();
            }

            case4CategoryChart = new Chart(
                categoryCanvas.getContext("2d"),
                {
                    type: "bar",

                    data: {
                        labels: categoryLabels,

                        datasets: [{
                            label: "Percentage",

                            data: categoryPercentages,

                            borderWidth: 1
                        }]
                    },

                    options: {
                        responsive: true,

                        maintainAspectRatio: false,

                        plugins: {
                            legend: {
                                display: true
                            }
                        },

                        scales: {
                            y: {
                                beginAtZero: true,

                                title: {
                                    display: true,

                                    text: "Percentage (%)"
                                }
                            }
                        }
                    }
                }
            );
        }


        // ==========================================
        // 3. ARREST COUNT PER YEAR
        // ==========================================

        const arrestLabels =
            data.arrest.map(item => item.year);

        const arrestCounts =
            data.arrest.map(item => item.count);


        const arrestCanvas =
            document.getElementById("case4ArrestChart");


        if (arrestCanvas) {

            if (case4ArrestChart) {
                case4ArrestChart.destroy();
            }

            case4ArrestChart = new Chart(
                arrestCanvas.getContext("2d"),
                {
                    type: "bar",

                    data: {
                        labels: arrestLabels,

                        datasets: [{
                            label: "Arrest Count",

                            data: arrestCounts,

                            borderWidth: 1
                        }]
                    },

                    options: {
                        responsive: true,

                        maintainAspectRatio: false,

                        plugins: {
                            legend: {
                                display: true
                            }
                        },

                        scales: {
                            y: {
                                beginAtZero: true
                            }
                        }
                    }
                }
            );
        }


    } catch (error) {

        console.error(
            "CASE 4 ERROR:",
            error
        );

    }

}
// =====================================================
// LOAD CRIME RECORDS
// =====================================================

async function loadCrimeRecords() {

    try {

        const response =
            await fetch(
                "/api/crimes"
            );


        const records =
            await response.json();


        createCrimeHeader();

        const table =
            document.getElementById(
                "crimeTable"
            );


        table.innerHTML = "";


        records.forEach(
            record => {

                const row =
                    document.createElement(
                        "tr"
                    );


                columns.forEach(
                    column => {

                        const cell =
                            document.createElement(
                                "td"
                            );


                        cell.textContent =
                            record[column.name] ?? "";


                        row.appendChild(
                            cell
                        );

                    }
                );


                // Actions

                const actionCell =
                    document.createElement(
                        "td"
                    );


                actionCell.innerHTML = `

                    <button
                        class="edit-button"
                        onclick='editCrime(${JSON.stringify(record)})'>

                        Edit

                    </button>


                    <button
                        class="delete-button"
                        onclick="deleteCrime(${record.id})">

                        Delete

                    </button>

                `;


                row.appendChild(
                    actionCell
                );


                table.appendChild(
                    row
                );

            }
        );

    }

    catch (error) {

        console.error(
            "CRUD error:",
            error
        );

    }

}


// =====================================================
// TABLE HEADER
// =====================================================

function createCrimeHeader() {

    const header =
        document.getElementById(
            "crimeHead"
        );


    header.innerHTML = "";


    columns.forEach(
        column => {

            const th =
                document.createElement(
                    "th"
                );


            th.textContent =
                column.name;


            header.appendChild(
                th
            );

        }
    );


    const action =
        document.createElement(
            "th"
        );


    action.textContent =
        "Actions";


    header.appendChild(
        action
    );

}


// =====================================================
// OPEN ADD FORM
// =====================================================

function openAddForm() {

    editingId = null;


    document.getElementById(
        "modalTitle"
    ).textContent =
        "Add Crime";


    createForm({});


    document.getElementById(
        "crimeModal"
    ).style.display =
        "flex";

}


// =====================================================
// EDIT CRIME
// =====================================================

function editCrime(record) {

    editingId =
        record.id;


    document.getElementById(
        "modalTitle"
    ).textContent =
        "Edit Crime";


    createForm(record);


    document.getElementById(
        "crimeModal"
    ).style.display =
        "flex";

}


// =====================================================
// CREATE FORM DYNAMICALLY
// =====================================================

function createForm(record) {

    const form =
        document.getElementById(
            "formFields"
        );


    form.innerHTML = "";


    columns.forEach(
        column => {

            const wrapper =
                document.createElement(
                    "div"
                );


            const label =
                document.createElement(
                    "label"
                );


            label.textContent =
                column.name;


            const input =
                document.createElement(
                    "input"
                );


            input.name =
                column.name;


            input.value =
                record[column.name] ?? "";


            if (
                column.name.toLowerCase()
                === "id"
                &&
                editingId !== null
            ) {

                input.disabled = true;

            }


            wrapper.appendChild(
                label
            );


            wrapper.appendChild(
                input
            );


            form.appendChild(
                wrapper
            );

        }
    );

}


// =====================================================
// SAVE FORM
// =====================================================

document.getElementById(
    "crimeForm"
).addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();


        const formData =
            new FormData(this);


        const data = {};


        formData.forEach(
            (value, key) => {

                data[key] = value;

            }
        );


        let url =
            "/api/crimes";


        let method =
            "POST";


        if (editingId !== null) {

            url =
                `/api/crimes/${editingId}`;

            method =
                "PUT";

        }


        try {

            const response =
                await fetch(
                    url,
                    {

                        method: method,

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(data)

                    }
                );


            const result =
                await response.json();


            if (!response.ok) {

                alert(
                    result.error ||
                    "Operation failed"
                );

                return;

            }


            alert(
                result.message
            );


            closeForm();

            loadDashboard();

        }

        catch (error) {

            console.error(error);

            alert(
                "Server error"
            );

        }

    }
);


// =====================================================
// DELETE
// =====================================================

async function deleteCrime(id) {

    if (
        !confirm(
            "Are you sure you want to delete this crime?"
        )
    ) {

        return;

    }


    try {

        const response =
            await fetch(
                `/api/crimes/${id}`,
                {
                    method: "DELETE"
                }
            );


        const result =
            await response.json();


        if (!response.ok) {

            alert(
                result.error
            );

            return;

        }


        alert(
            result.message
        );


        loadDashboard();

    }

    catch (error) {

        console.error(error);

        alert(
            "Delete failed"
        );

    }

}


// =====================================================
// CLOSE FORM
// =====================================================

function closeForm() {

    document.getElementById(
        "crimeModal"
    ).style.display =
        "none";

}


// =====================================================
// START
// =====================================================

document.addEventListener(
    "DOMContentLoaded",
    loadDashboard,
    loadCase4()
);