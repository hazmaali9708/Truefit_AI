document.addEventListener("DOMContentLoaded", () => {
  const pairs = [
    ["person_image", "person-preview"],
    ["garment_image", "garment-preview"]
  ];

  pairs.forEach(([inputId, previewId]) => {
    const input = document.getElementById(inputId);
    const preview = document.getElementById(previewId);
    if (!input || !preview) return;

    input.addEventListener("change", () => {
      const file = input.files && input.files[0];
      if (!file) {
        preview.removeAttribute("src");
        preview.style.display = "none";
        return;
      }

      const allowed = ["image/jpeg", "image/png"];
      if (!allowed.includes(file.type)) {
        alert("Please select a JPG or PNG image.");
        input.value = "";
        preview.style.display = "none";
        return;
      }

      preview.src = URL.createObjectURL(file);
      preview.style.display = "block";
    });
  });

  const uploadForm = document.querySelector(".tryon-form");
  if (uploadForm) {
    uploadForm.addEventListener("submit", (event) => {
      const person = document.getElementById("person_image")?.files?.[0];
      const garment = document.getElementById("garment_image")?.files?.[0];
      if (!person || !garment) {
        event.preventDefault();
        alert("Please select both images.");
        return;
      }
      if (person.size + garment.size > 10 * 1024 * 1024) {
        event.preventDefault();
        alert("The combined image size must be 10 MB or less.");
      }
    });
  }
});
