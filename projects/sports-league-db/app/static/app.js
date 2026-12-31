function showSection(id) {
   document.querySelectorAll("section").forEach(section => {
       section.hidden = section.id !== id;
   });
}

async function request(url, options = {}) {
   const response = await fetch(url, options);
   const data = await response.json();

   if (!response.ok) {
       throw new Error(data.error);
   }

   return data;
}

function displayTable(id, data) {
   const container = document.getElementById(id);
   container.replaceChildren();

   const table = document.createElement("table");
   const header = table.insertRow();

   for (const column of data.columns) {
       const th = document.createElement("th");
       th.textContent = column;
       header.appendChild(th);
   }

   for (const row of data.rows) {
       const tr = table.insertRow();

       for (const column of data.columns) {
           const td = tr.insertCell();
           td.textContent = row[column] ?? "";
       }
   }

   container.appendChild(table);
}

function displaySQL(id, sql) {
   document.getElementById(id).textContent = sql;
}

async function loadPlayers() {
   try {
       const data = await request("/api/players");

       displayTable("players-table", data);
       displaySQL("players-sql", data.sql);

   } catch (error) {
       document.getElementById("players-table").textContent =
           error.message;
   }
}

async function searchPlayers() {
   const name = document.getElementById("search-name").value;

   try {
       const data = await request(
           "/api/search/" + encodeURIComponent(name)
       );

       displayTable("search-table", data);
       displaySQL("search-sql", data.sql);

   } catch (error) {
       document.getElementById("search-table").textContent =
           error.message;
   }
}

async function loadStandings() {
   try {
       const data = await request("/api/standings");

       displayTable("standings-table", data);
       displaySQL("standings-sql", data.sql);

   } catch (error) {
       document.getElementById("standings-table").textContent =
           error.message;
   }
}

document.getElementById("player-form").addEventListener(
   "submit", async function(event) {

       event.preventDefault();

       const player = {
           player_num: Number(document.getElementById("player_num").value),
           first_name: document.getElementById("first_name").value,
           last_name: document.getElementById("last_name").value,
           d_o_b: document.getElementById("d_o_b").value,
           team_num: Number(document.getElementById("team_num").value),
           jersey_num: Number(document.getElementById("jersey_num").value)
       };

       const message = document.getElementById("insert-message");

       try {
           const data = await request("/api/add-player", {
               method: "POST",
               headers: {
                   "Content-Type": "application/json"
               },
               body: JSON.stringify(player)
           });

           message.textContent = data.message;
           message.className = "success-message";
           displaySQL("insert-sql", data.sql);

       } catch (error) {
           message.textContent = error.message;
           message.className = "error-message";
       }
   }
);