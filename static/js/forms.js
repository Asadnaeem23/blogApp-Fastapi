/**
 * forms.js — Shared helpers for all form pages.
 *
 * KEY CONCEPT: Why JavaScript fetch() instead of plain HTML <form> POST?
 * ─────────────────────────────────────────────────────────────────────
 * Your FastAPI endpoints expect JSON bodies (Content-Type: application/json).
 * A normal HTML <form> sends "application/x-www-form-urlencoded" data.
 * Using fetch() lets us:
 *   1. Send JSON to your existing /api/ endpoints
 *   2. Read the JSON response and show nice feedback (toasts)
 *   3. Stay on the same page instead of a full reload
 *
 * AUTH TODO: When you add authentication, you'll want to:
 *   - Add an "Authorization" header to every fetch() call, e.g.:
 *     headers: { "Authorization": "Bearer " + token, ... }
 *   - Or use cookies with credentials: "include" in the fetch options.
 */


// ─── Toast Notification ─────────────────────────────────────────────────────
// A "toast" is a small popup message that appears briefly, then fades away.
// We use it to tell the user "Success!" or "Something went wrong".

/**
 * Show a toast notification.
 * @param {string} message - The text to display.
 * @param {"success"|"danger"|"warning"} type - Bootstrap color class.
 */
function showToast(message, type = "success") {
  const container = document.getElementById("toast-container");
  if (!container) return;

  // Create a Bootstrap 5 toast element dynamically.
  const toastEl = document.createElement("div");
  toastEl.className = `toast align-items-center text-bg-${type} border-0 show`;
  toastEl.setAttribute("role", "alert");
  toastEl.innerHTML = `
    <div class="d-flex">
      <div class="toast-body">${message}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto"
              data-bs-dismiss="toast" aria-label="Close"></button>
    </div>
  `;
  container.appendChild(toastEl);

  // Auto-remove after 4 seconds.
  setTimeout(() => {
    toastEl.classList.remove("show");
    setTimeout(() => toastEl.remove(), 300);
  }, 4000);
}


// ─── API Request Helper ──────────────────────────────────────────────────────
// Wraps the browser's fetch() API so every form doesn't repeat the same code.

/**
 * Make a JSON API request.
 * @param {string} url    - The API endpoint, e.g. "/api/posts"
 * @param {string} method - HTTP method: "GET", "POST", "PATCH", "DELETE"
 * @param {Object|null} body - The JSON body to send (null for GET/DELETE).
 * @returns {Promise<Object|null>} The parsed JSON response, or null for 204.
 */
async function apiRequest(url, method = "GET", body = null) {
  const token = localStorage.getItem("access_token");
  const options = {
    method: method,
    headers: {
      "Content-Type": "application/json",
    },
  };

  if (token) {
    options.headers.Authorization = `Bearer ${token}`;
  }

  // Only attach a body for methods that send data (POST, PUT, PATCH).
  // GET and DELETE don't have a request body.
  if (body && method !== "GET" && method !== "DELETE") {
    options.body = JSON.stringify(body);
  }

  // fetch() returns a Response object. We check if it's OK (status 200-299).
  const response = await fetch(url, options);

  // 204 No Content means success but no body (used by DELETE).
  if (response.status === 204) {
    return null;
  }

  // Try to parse the response body as JSON.
  const data = await response.json();

  // If the server returned an error status, throw it so the caller can catch it.
  if (!response.ok) {
    // FastAPI returns errors like: { "detail": "Post not found" }
    // or validation errors like: { "detail": [ { "msg": "...", ... } ] }
    const errorMessage = typeof data.detail === "string"
      ? data.detail
      : data.detail?.map(e => e.msg).join(", ") || "Something went wrong";
    throw new Error(errorMessage);
  }

  return data;
}


// ─── Form Submission Helpers ─────────────────────────────────────────────────
// Each form page calls one of these. They all follow the same pattern:
//   1. Prevent the default HTML form submission (which would reload the page)
//   2. Gather form field values
//   3. Call apiRequest() to send JSON to the API
//   4. Show a toast on success or error
//   5. Optionally redirect the user


/**
 * Set up the "Create User" form.
 * Called from create_user.html.
 */
function initCreateUserForm() {
  const form = document.getElementById("create-user-form");
  if (!form) return;

  // "submit" event fires when the user clicks the Submit button or presses Enter.
  form.addEventListener("submit", async (event) => {
    // preventDefault() stops the browser from doing a normal form POST.
    // Without this, the page would reload and your JS code wouldn't run.
    event.preventDefault();

    const submitBtn = form.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Creating…';

    try {
      const body = {
        username: form.username.value.trim(),
        email: form.email.value.trim(),
        // AUTH TODO: When you add auth, also send the password here:
        // password: form.password.value,
      };

      const user = await apiRequest("/api/users/", "POST", body);
      showToast(`User "${user.username}" created successfully!`, "success");

      // Reset the form fields after success.
      form.reset();
    } catch (err) {
      showToast(err.message, "danger");
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = 'Create Account';
    }
  });
}


/**
 * Set up the "Create Post" form.
 * Called from create_post.html.
 */
function initCreatePostForm() {
  const form = document.getElementById("create-post-form");
  if (!form) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const submitBtn = form.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Publishing…';

    try {
      const body = {
        title: form.title.value.trim(),
        content: form.content.value.trim(),
      };

      const post = await apiRequest("/api/posts", "POST", body);
      showToast(`Post "${post.title}" published!`, "success");

      // Redirect to the new post's page after a short delay.
      setTimeout(() => {
        window.location.href = `/posts/${post.id}`;
      }, 1000);
    } catch (err) {
      showToast(err.message, "danger");
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = 'Publish Post';
    }
  });
}


/**
 * Set up the "Edit Post" form.
 * Called from edit_post.html.
 * The post data is already embedded in the template via Jinja2,
 * so we just handle the form submission.
 */
function initEditPostForm(postId) {
  const form = document.getElementById("edit-post-form");
  if (!form) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const submitBtn = form.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Saving…';

    try {
      // PATCH sends only the fields that changed.
      // This is different from PUT, which replaces the entire resource.
      const body = {
        title: form.title.value.trim(),
        content: form.content.value.trim(),
      };

      const post = await apiRequest(`/api/posts/${postId}`, "PATCH", body);
      showToast("Post updated successfully!", "success");

      // Redirect back to the post detail page.
      setTimeout(() => {
        window.location.href = `/posts/${postId}`;
      }, 1000);
    } catch (err) {
      showToast(err.message, "danger");
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = 'Save Changes';
    }
  });
}


/**
 * Delete a post via the API. Called from the delete modal on post.html.
 * @param {number} postId - The ID of the post to delete.
 */
async function deletePost(postId) {
  const deleteBtn = document.getElementById("confirm-delete-btn");
  if (deleteBtn) {
    deleteBtn.disabled = true;
    deleteBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Deleting…';
  }

  try {
    // DELETE returns 204 No Content on success — no response body.
    await apiRequest(`/api/posts/${postId}`, "DELETE");
    showToast("Post deleted successfully!", "success");

    // Close the modal, then redirect to home.
    const modal = bootstrap.Modal.getInstance(document.getElementById("deleteModal"));
    if (modal) modal.hide();

    setTimeout(() => {
      window.location.href = "/";
    }, 1000);
  } catch (err) {
    showToast(err.message, "danger");
    if (deleteBtn) {
      deleteBtn.disabled = false;
      deleteBtn.innerHTML = 'Delete';
    }
  }
}
