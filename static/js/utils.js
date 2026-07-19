export function getErrorMessage(error) {
  const detail = error?.detail ?? error?.message ?? error;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => item?.msg || item?.message || String(item))
      .join(", ");
  }

  return "Something went wrong. Please try again.";
}

export function showModal(modalId) {
  const modalElement = document.getElementById(modalId);
  if (!modalElement) return;

  bootstrap.Modal.getOrCreateInstance(modalElement).show();
}

export function hideModal(modalId) {
  const modalElement = document.getElementById(modalId);
  if (!modalElement) return;

  const modal = bootstrap.Modal.getInstance(modalElement);
  if (modal) {
    modal.hide();
  }
}
