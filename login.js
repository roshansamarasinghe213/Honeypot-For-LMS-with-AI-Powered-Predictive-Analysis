// Ensure the form submission is validated
document.getElementById('loginForm').addEventListener('submit', function(event) {
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;

  if (!email || !password) {
      alert('Please fill in both fields.');
      event.preventDefault(); // Prevent submission if fields are empty
  }
});
