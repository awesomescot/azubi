// Interest forms. Each form is sent to the Azubi form API (the api/ folder in
// this repository), which stores it. See "The form API" in README.md.
var API_URL = 'https://azubi.scotsgym.duckdns.org/interest';

// When previewing the site on this computer, send to an API running here too
// (see "Run it on your computer" in README.md).
if (location.hostname === 'localhost' || location.hostname === '127.0.0.1') {
  API_URL = 'http://localhost:8080/interest';
}

// The text of a label without the control inside it, and without "(optional)".
function labelText(el) {
  var copy = el.cloneNode(true);
  copy.querySelectorAll('input, select, textarea').forEach(function (c) { c.remove(); });
  return copy.textContent.replace(/\(optional\)/i, '').trim();
}

// Collects a form into what the API expects: name, email and ZIP by
// themselves, and every other question under "answers", keyed by its label.
function collect(f) {
  var data = { form: f.id.replace('form-', ''), name: '', email: '', zip: '', website: '', answers: {} };

  f.querySelectorAll('.field').forEach(function (field) {
    var control = field.querySelector('input, select, textarea');
    var label = field.querySelector('label');
    if (!control || !label) return;
    var value = control.value.trim();
    var key = control.id.split('-').pop();
    if (key === 'name' || key === 'email' || key === 'zip') data[key] = value;
    else if (value) data.answers[labelText(label)] = value;
  });

  f.querySelectorAll('fieldset').forEach(function (set) {
    var picked = [];
    set.querySelectorAll('input[type=checkbox]:checked').forEach(function (box) {
      picked.push(labelText(box.closest('label')));
    });
    if (picked.length) data.answers[labelText(set.querySelector('legend'))] = picked;
  });

  data.website = f.querySelector('input[name=website]').value;
  return data;
}

document.querySelectorAll('form').forEach(function (f) {
  // A field people never see. Programs that fill in every field give it a
  // value, and the API quietly drops those submissions.
  var trap = document.createElement('input');
  trap.type = 'text';
  trap.name = 'website';
  trap.tabIndex = -1;
  trap.autocomplete = 'off';
  trap.hidden = true;
  trap.setAttribute('aria-hidden', 'true');
  f.appendChild(trap);

  var note = f.querySelector('.note');
  var button = f.querySelector('button[type=submit]');
  var email = f.querySelector('input[type=email]');
  note.hidden = true;

  f.addEventListener('submit', function (e) {
    e.preventDefault();
    note.hidden = false;
    if (!email.value || !email.checkValidity()) {
      note.textContent = 'Please enter an email address so we can reach you.';
      email.focus();
      return;
    }

    button.disabled = true;
    note.textContent = 'Sending…';

    fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(collect(f))
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (body) {
        if (res.ok) {
          f.reset();
          note.textContent = 'Thanks, you are on the list. We will email you when classes open.';
        } else {
          note.textContent = body.error || 'Sorry, that did not send. Please try again in a little while.';
        }
      });
    }).catch(function () {
      note.textContent = 'Sorry, that did not send. Please check your connection and try again.';
    }).then(function () {
      button.disabled = false;
    });
  });
});

// Class details. A link such as /vans/#electrical opens that class, and
// opening a class puts its name in the address so the link can be shared.
function openClassFromAddress() {
  var id = location.hash.slice(1);
  var el = id && document.getElementById(id);
  if (el && el.classList.contains('klass')) { el.open = true; el.scrollIntoView(); }
}
openClassFromAddress();
window.addEventListener('hashchange', openClassFromAddress);
document.querySelectorAll('.klass').forEach(function (k) {
  k.addEventListener('toggle', function () {
    if (k.open && history.replaceState) history.replaceState(null, '', '#' + k.id);
  });
});
