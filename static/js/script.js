document.addEventListener("DOMContentLoaded", () => {
  const tabButtons = document.querySelectorAll(".tab-btn");
  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      tabButtons.forEach((b) => b.classList.remove("is-active"));
      document.querySelectorAll(".tab-body").forEach((body) => body.classList.remove("is-active"));

      btn.classList.add("is-active");
      const target = document.getElementById(`tab-${btn.dataset.tab}`);
      if (target) target.classList.add("is-active");
    });
  });
});
