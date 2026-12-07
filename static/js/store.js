// Small storefront helpers: flash dismissal and quantity steppers.
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.flash button[data-dismiss]').forEach(function (button) {
    button.addEventListener('click', function () {
      var flash = button.closest('.flash');
      if (flash) flash.remove();
    });
  });

  document.querySelectorAll('[data-qty-step]').forEach(function (button) {
    button.addEventListener('click', function () {
      var input = document.getElementById(button.getAttribute('data-qty-step'));
      if (!input) return;
      var step = parseInt(button.getAttribute('data-step'), 10) || 1;
      var value = parseInt(input.value, 10) || 1;
      var min = parseInt(input.getAttribute('min'), 10) || 1;
      var max = parseInt(input.getAttribute('max'), 10) || 999;
      input.value = Math.min(Math.max(value + step, min), max);
    });
  });
});
