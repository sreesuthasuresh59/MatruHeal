// 🔹 Screen navigation
function goTo(screenId) {
  const screens = document.querySelectorAll(".screen");
  screens.forEach(screen => {
    screen.classList.remove("active");
  });

  const target = document.getElementById(screenId);
  if (target) {
    target.classList.add("active");
  }
}

// 🔹 Submit screening + send to backend
function submitScreening() {

  // 🔹 Prepare data (district ONLY if user shared details)
  const data = {
    name: document.getElementById("name")?.value || null,
    contact: document.getElementById("contact")?.value || null,
    district: document.getElementById("district")?.value || null,

    q1: +document.getElementById("q1").value,
    q2: +document.getElementById("q2").value,
    q3: +document.getElementById("q3").value,
    q4: +document.getElementById("q4").value,
    q5: +document.getElementById("q5").value,
    q6: +document.getElementById("q6").value,
    q7: +document.getElementById("q7").value,
    q8: +document.getElementById("q8").value,
    q9: +document.getElementById("q9").value,
    q10: +document.getElementById("q10").value
  };

  fetch("/submit-screening", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
  })
    .then(res => res.json())
    .then(res => {
      document.getElementById("riskText").innerText =
        "Your emotional risk level is: " + res.risk;

      const hasDetails = data.name || data.contact;

      // 🔹 Follow-up button (identified users only)
      const followUpBtn = document.getElementById("followUpBtn");
      if (followUpBtn) {
        followUpBtn.style.display = hasDetails ? "block" : "none";
      }

      // 🔹 District selector for anonymous users ONLY
      const anonBox = document.getElementById("anonDistrictBox");
      if (anonBox) {
        anonBox.style.display = hasDetails ? "none" : "block";
      }

      goTo("result");
    })
    .catch(err => {
      console.error(err);
      alert("Something went wrong. Please try again.");
    });
}

// 🔹 Request follow-up call/session (identified users)
function requestFollowUp() {
  fetch("/request-followup", {
    method: "POST"
  })
    .then(res => res.json())
    .then(() => {
      alert("Your follow-up request has been sent safely.");
    })
    .catch(err => {
      console.error(err);
      alert("Unable to send request. Please try again.");
    });
}

// 🔹 Request anonymous NGO support (district REQUIRED here)
function requestAnonymousSupport() {
  const district = document.getElementById("anonDistrict")?.value;

  if (!district) {
    alert("Please select your district. It is used only for anonymous regional analysis.");
    return;
  }

  fetch("/request-anonymous-support", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ district })
  })
    .then(res => res.json())
    .then(() => {
      alert("You are now connected anonymously. An NGO volunteer will respond soon.");
    })
    .catch(err => {
      console.error(err);
      alert("Unable to start anonymous chat. Please try again.");
    });
}
