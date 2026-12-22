
document.addEventListener("DOMContentLoaded", function () {
    const inputs = document.querySelectorAll(".rupiah-input");

    inputs.forEach(function (input) {
        input.addEventListener("input", function () {
            let angka = this.value.replace(/\D/g, "");

            this.value = angka.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
        });
    });

    document.querySelectorAll("form").forEach(function (form) {
        form.addEventListener("submit", function () {
            form.querySelectorAll(".rupiah-input").forEach(function (input) {
                input.value = input.value.replace(/\./g, "");
            });
        });
    });
});
