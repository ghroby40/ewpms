const API = import.meta.env.VITE_API_URL || "";

function errorMessage(payload, fallback) {
  const detail = payload?.detail ?? payload?.message;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => {
      if (typeof item === "string") return item;
      const field = Array.isArray(item?.loc) ? item.loc.filter((part) => part !== "body").join(" → ") : "";
      const message = item?.msg || item?.message || "قيمة غير صحيحة";
      return field ? `${field}: ${message}` : message;
    }).join("؛ ");
  }
  if (detail && typeof detail === "object") {
    return detail.message || detail.msg || JSON.stringify(detail);
  }
  return fallback;
}

export async function api(path, options = {}) {
  const csrf = document.cookie.split("; ").find(x => x.startsWith("ewpms_csrf="))?.split("=")[1];
  let response;
  try {
    response = await fetch(API + path, {
      credentials: "include",
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(csrf ? {"X-CSRF-Token": decodeURIComponent(csrf)} : {}),
        ...options.headers
      }
    });
  } catch {
    throw new Error("تعذر الاتصال بخادم EWPMS. تأكد من تشغيل البرنامج ثم أعد المحاولة.");
  }
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(errorMessage(payload, `تعذر تنفيذ الطلب (HTTP ${response.status})`));
  }
  if (response.status === 204) return null;
  return response.json();
}
