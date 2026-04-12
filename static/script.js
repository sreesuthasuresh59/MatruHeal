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

// 🔹 Validate identified login before screening
function validateAndGoToScreening() {
  const contact = document.getElementById("contact").value.trim();
  const errorMsg = document.getElementById("loginError");
  if (!contact) {
    errorMsg.style.display = "block";
  } else {
    errorMsg.style.display = "none";
    goTo('screening');
  }
}

// 🔹 Submit screening + send to backend
function submitScreening() {

  // 🔹 Prepare data (district ONLY if user shared details)
  const data = {
    name: document.getElementById("name")?.value || null,
    contact: document.getElementById("contact")?.value || null,
    district: document.getElementById("identifiedDistrict")?.value || null,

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
        
      window.currentScreeningId = res.screening_id;

      const hasDetails = data.name || data.contact;

      const followUpContainer = document.getElementById("followUpContainer");
      const chatAnonBtn = document.getElementById("chatAnonBtn");
      const chatIdentifiedBtn = document.getElementById("chatIdentifiedBtn");
      const switchIdentifiedBtn = document.getElementById("switchIdentifiedBtn");
      const anonDistrictBox = document.getElementById("anonDistrictBox");

      if (hasDetails) {
        if(followUpContainer) followUpContainer.style.display = "block";
        if(chatAnonBtn) chatAnonBtn.style.display = "none";
        if(switchIdentifiedBtn) switchIdentifiedBtn.style.display = "none";
        if(chatIdentifiedBtn) chatIdentifiedBtn.style.display = "inline-block";
        if(anonDistrictBox) anonDistrictBox.style.display = "none";
      } else {
        if(followUpContainer) followUpContainer.style.display = "none";
        if(chatAnonBtn) chatAnonBtn.style.display = "inline-block";
        if(switchIdentifiedBtn) switchIdentifiedBtn.style.display = "inline-block";
        if(chatIdentifiedBtn) chatIdentifiedBtn.style.display = "none";
        if(anonDistrictBox) anonDistrictBox.style.display = "block";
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
  const preferredTime = document.getElementById("identifiedPreferredTime").value;
  if (!preferredTime) {
    alert("Please select a preferred time for the call.");
    return;
  }
  
  fetch("/request-followup", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ screening_id: window.currentScreeningId, preferred_time: preferredTime })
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

// 🔹 Switch to Identified Mode functions
function showSwitchForm() {
  document.getElementById("chatAnonBtn").style.display = "none";
  document.getElementById("switchIdentifiedBtn").style.display = "none";
  document.getElementById("switchForm").style.display = "block";
}

function submitSwitch() {
  const name = document.getElementById("switchName").value.trim();
  const contact = document.getElementById("switchContact").value.trim();
  const district = document.getElementById("switchDistrict")?.value || null;
  const preferredTime = document.getElementById("switchPreferredTime").value;
  const errorMsg = document.getElementById("switchError");

  if (!contact) {
    errorMsg.style.display = "block";
    return;
  }
  if (!preferredTime) {
    alert("Please select a preferred time for the call.");
    return;
  }
  errorMsg.style.display = "none";

  fetch("/update-details", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ screening_id: window.currentScreeningId, name: name, contact: contact, district: district, preferred_time: preferredTime })
  })
    .then(res => res.json())
    .then(data => {
      if (data.status === 'ok') {
         // After saving, act like identified user submitting follow-up
         document.getElementById("switchForm").style.display = "none";
         const followUpContainer = document.getElementById("followUpContainer");
         if(followUpContainer) followUpContainer.style.display = "block";
         alert("Thank you. Your details are securely saved. You can now request a follow-up call.");
      }
    })
    .catch(err => console.error(err));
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
    body: JSON.stringify({ district: district, screening_id: window.currentScreeningId })
  })
    .then(res => res.json())
    .then(() => {
      window.location.href = "/chat/" + window.currentScreeningId;
    })
    .catch(err => {
      console.error(err);
      alert("Unable to start anonymous chat. Please try again.");
    });
}

// 🔹 Start identified chat
function startIdentifiedChat() {
  fetch("/request-anonymous-support", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ screening_id: window.currentScreeningId })
  })
    .then(res => res.json())
    .then(() => {
      window.location.href = "/chat/" + window.currentScreeningId;
    })
    .catch(err => {
      console.error(err);
      alert("Unable to start chat. Please try again.");
    });
}
