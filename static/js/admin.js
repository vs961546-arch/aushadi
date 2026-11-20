"use strict";

document.querySelectorAll(".edit-medicine").forEach((button) => {
    button.addEventListener("click", () => {
        const medicine = JSON.parse(button.closest("tr").dataset.medicine);
        document.getElementById("edit-medicine-id").value = medicine.medicine_id;
        Object.keys(medicine).forEach((key) => {
            const field = document.getElementById(`edit-${key}`);
            if (field) field.value = medicine[key] || "";
        });
        document.getElementById("edit-record").scrollIntoView({ behavior: "smooth" });
        document.getElementById("edit-brand_name").focus();
    });
});
