function createCourse() {
    alert("Redirecting to create a new course...");
    // Implement redirection logic here if needed
  }
  
  function manageAssignments() {
    alert("Redirecting to manage assignments...");
    // Implement redirection logic here if needed
  }
  
  function evaluateSubmissions() {
    alert("Redirecting to evaluate submissions...");
    // Implement redirection logic here if needed
  }
  
  // Add event listener for the Create Course form submission
  document.getElementById("createCourseForm").addEventListener("submit", function (e) {
    e.preventDefault(); // Prevent default form submission behavior
  
    // Collect form data
    const courseRegId = document.getElementById("courseRegId").value;
    const courseName = document.getElementById("courseName").value;
    const lecturerName = document.getElementById("lecturerName").value;
    const courseDescription = document.getElementById("courseDescription").value;
    const courseContent = document.getElementById("courseContent").files[0]; // Uploaded file
  
    // Ensure all required fields are filled
    if (!courseRegId || !courseName || !lecturerName || !courseDescription || !courseContent) {
      alert("Please fill all the required fields, including uploading a course file.");
      return;
    }
  
    // Create FormData object to handle file and form submission
    const formData = new FormData();
    formData.append("courseRegId", courseRegId);
    formData.append("courseName", courseName);
    formData.append("lecturerName", lecturerName);
    formData.append("courseDescription", courseDescription);
    formData.append("courseContent", courseContent);
  
    // Debugging: Log formData keys and values (optional)
    for (let [key, value] of formData.entries()) {
      console.log(`${key}: ${value}`);
    }
  
    // Send the form data to the backend using fetch
    fetch("create_course.php", {
      method: "POST",
      body: formData,
    })
      .then((response) => response.json()) // Parse the response as JSON
      .then((data) => {
        if (data.success) {
          // Success: Notify the user and reset the form
          alert("Course created successfully!");
          document.getElementById("createCourseForm").reset(); // Clear form inputs
          const modal = bootstrap.Modal.getInstance(document.getElementById("createCourseModal"));
          modal.hide(); // Close the modal
        } else {
          // Failure: Show error message
          alert("Failed to create course: " + data.message);
        }
      })
      .catch((error) => {
        // Handle fetch errors
        console.error("Error:", error);
        alert("An error occurred while creating the course. Please try again.");
      });
  });
  
  
  