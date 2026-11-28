// Interest forms. They are not connected to anything yet, so nothing is sent.
// To connect them, see "Connecting the forms" in README.md.
document.querySelectorAll('form').forEach(function (f) {
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var note = f.querySelector('.note'), email = f.querySelector('input[type=email]');
    note.hidden = false;
    if (!email.value || !email.checkValidity()) {
      note.textContent = 'Please enter an email address so we can reach you.';
      email.focus();
      return;
    }
    note.textContent = 'Sign-ups are not open yet, so this was not sent. Please check back soon.';
  });
});
