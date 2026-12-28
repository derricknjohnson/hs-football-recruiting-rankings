const rankingsBody = document.getElementById("rankings-body");
const profileSection = document.getElementById("profile");
const positionFilter = document.getElementById("position-filter");
const classFilter = document.getElementById("class-filter");
const searchInput = document.getElementById("search-input");

let allRankings = [];

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

function scoreCell(score) {
  if (score === null || score === undefined) return "<td>—</td>";
  return `<td>${score.toFixed(1)}
    <div class="bar"><div class="bar-fill" style="width:${score}%"></div></div>
  </td>`;
}

function renderRankings() {
  const search = searchInput.value.trim().toLowerCase();
  const rows = allRankings.filter(
    (r) => !search || r.name.toLowerCase().includes(search)
  );

  if (rows.length === 0) {
    rankingsBody.innerHTML =
      '<tr><td colspan="9">No players match those filters.</td></tr>';
    return;
  }

  rankingsBody.innerHTML = rows
    .map(
      (r, i) => `<tr data-player-id="${r.id}">
        <td>${i + 1}</td>
        <td><strong>${escapeHtml(r.name)}</strong></td>
        <td>${escapeHtml(r.position)}</td>
        <td>${r.class_year}</td>
        <td class="overall">${r.overall?.toFixed(1) ?? "—"}</td>
        ${scoreCell(r.measurables_score)}
        ${scoreCell(r.production_score)}
        ${scoreCell(r.film_score)}
        <td>${r.confidence}%</td>
      </tr>`
    )
    .join("");

  rankingsBody.querySelectorAll("tr[data-player-id]").forEach((row) => {
    row.addEventListener("click", () =>
      loadProfile(Number(row.dataset.playerId))
    );
  });
}

async function loadRankings() {
  const params = new URLSearchParams();
  if (positionFilter.value) params.set("position", positionFilter.value);
  if (classFilter.value) params.set("class_year", classFilter.value);

  const response = await fetch(`/api/rankings?${params}`);
  allRankings = await response.json();
  renderRankings();
}

function formatHeight(inches) {
  if (!inches) return "—";
  return `${Math.floor(inches / 12)}'${inches % 12}"`;
}

function statRows(stats) {
  if (!stats) return "<li>No stats on file</li>";
  const labels = {
    games_played: "Games",
    passing_yards: "Passing yards",
    passing_tds: "Passing TDs",
    interceptions_thrown: "INTs thrown",
    rushing_yards: "Rushing yards",
    rushing_tds: "Rushing TDs",
    receptions: "Receptions",
    receiving_yards: "Receiving yards",
    receiving_tds: "Receiving TDs",
    tackles: "Tackles",
    sacks: "Sacks",
    interceptions: "Interceptions",
    pancake_blocks: "Pancake blocks",
  };
  return Object.entries(labels)
    .filter(([key]) => stats[key] !== null && stats[key] !== undefined)
    .map(([key, label]) => `<li><span>${label}</span><strong>${stats[key]}</strong></li>`)
    .join("");
}

async function loadProfile(playerId) {
  const response = await fetch(`/api/players/${playerId}`);
  if (!response.ok) return;
  const p = await response.json();
  const m = p.measurables ?? {};

  const recruiting = p.recruiting.length
    ? p.recruiting
        .map(
          (r) => `<li><span>${escapeHtml(r.college)} (${escapeHtml(r.level ?? "")})</span>
            <span class="badge ${escapeHtml(r.status)}">${escapeHtml(r.status)}</span></li>`
        )
        .join("")
    : "<li>No offers or interest yet</li>";

  const film = p.film_grades.length
    ? p.film_grades
        .map(
          (g) => `<li><span>${escapeHtml(g.trait.replaceAll("_", " "))}</span>
            <strong>${g.grade}/10</strong></li>`
        )
        .join("")
    : "<li>No film grades yet</li>";

  profileSection.innerHTML = `
    <h2>${escapeHtml(p.first_name)} ${escapeHtml(p.last_name)}</h2>
    <p class="subtitle">${escapeHtml(p.position)} · Class of ${p.class_year} ·
      ${formatHeight(p.height_inches)}, ${p.weight_lbs ?? "—"} lbs ·
      ${escapeHtml(p.school_name ?? "")} (${escapeHtml(p.hometown ?? "")},
      ${escapeHtml(p.state ?? "")})</p>
    <div class="profile-grid">
      <div>
        <h3>Ranking breakdown</h3>
        <ul>
          <li><span>Overall</span><strong>${p.ranking?.overall?.toFixed(1) ?? "—"}</strong></li>
          <li><span>Measurables (40%)</span><strong>${p.ranking?.measurables_score?.toFixed(1) ?? "—"}</strong></li>
          <li><span>Production (35%)</span><strong>${p.ranking?.production_score?.toFixed(1) ?? "—"}</strong></li>
          <li><span>Film (25%)</span><strong>${p.ranking?.film_score?.toFixed(1) ?? "—"}</strong></li>
          <li><span>Data confidence</span><strong>${p.ranking?.confidence ?? "—"}%</strong></li>
        </ul>
      </div>
      <div>
        <h3>Measurables ${m.verified ? "(verified)" : "(self-reported)"}</h3>
        <ul>
          <li><span>40-yard dash</span><strong>${m.forty_yard_dash ?? "—"}</strong></li>
          <li><span>Shuttle</span><strong>${m.shuttle ?? "—"}</strong></li>
          <li><span>Vertical</span><strong>${m.vertical_jump ?? "—"} in</strong></li>
          <li><span>Bench</span><strong>${m.bench_press_lbs ?? "—"} lbs</strong></li>
          <li><span>Squat</span><strong>${m.squat_lbs ?? "—"} lbs</strong></li>
        </ul>
      </div>
      <div>
        <h3>Season stats</h3>
        <ul>${statRows(p.season_stats)}</ul>
      </div>
      <div>
        <h3>Film grades</h3>
        <ul>${film}</ul>
      </div>
      <div>
        <h3>Recruiting</h3>
        <ul>${recruiting}</ul>
      </div>
    </div>`;

  profileSection.classList.remove("hidden");
  profileSection.scrollIntoView({ behavior: "smooth" });
}

positionFilter.addEventListener("change", loadRankings);
classFilter.addEventListener("change", loadRankings);
searchInput.addEventListener("input", renderRankings);

loadRankings();