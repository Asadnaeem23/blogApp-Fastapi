function formatPostDate(dateString) {
  const date = new Date(dateString);
  return date.toLocaleDateString(undefined, {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

function renderPost(post) {
  return `
    <article class="content-section py-3 px-4 mb-4">
      <div class="d-flex align-items-start gap-4">
        <img class="rounded-circle article-img flex-shrink-0"
             src="${post.author.image_path}"
             alt="${post.author.username}'s profile picture"
             width="64"
             height="64"
             loading="lazy">
        <div class="flex-grow-1">
          <div class="article-metadata mb-2">
            <a class="me-2" href="/users/${post.author.id}/posts">${post.author.username}</a>
            <small class="text-body-secondary">${formatPostDate(post.date_posted)}</small>
          </div>
          <h2>
            <a class="article-title" href="/posts/${post.id}">${post.title}</a>
          </h2>
          <p class="article-content">${post.content}</p>
        </div>
      </div>
    </article>
  `;
}

async function fetchNextPosts(feedUrl, page, limit) {
  const response = await fetch(`${feedUrl}?page=${page}&limit=${limit}`);
  if (!response.ok) {
    throw new Error(`Failed to load more posts (${response.status})`);
  }
  return response.json();
}

export function initShowMorePosts() {
  const feed = document.getElementById("posts-feed");
  const button = document.getElementById("show-more-posts");

  if (!feed || !button) {
    return;
  }

  const list = document.getElementById("posts-list");
  if (!list) {
    return;
  }

  const feedUrl = feed.dataset.feedUrl;
  let currentPage = Number(feed.dataset.page || "1");
  const limit = Number(feed.dataset.limit || "10");

  button.addEventListener("click", async () => {
    button.disabled = true;
    const originalText = button.textContent;
    button.textContent = "Loading…";

    try {
      const nextPage = currentPage + 1;
      const payload = await fetchNextPosts(feedUrl, nextPage, limit);
      const posts = payload?.data || [];

      posts.forEach((post) => {
        list.insertAdjacentHTML("beforeend", renderPost(post));
      });

      currentPage = payload.pagination?.page || nextPage;
      feed.dataset.page = String(currentPage);
      feed.dataset.hasNext = payload.pagination?.has_next ? "true" : "false";
      feed.dataset.nextPage = String(currentPage + 1);

      if (!payload.pagination?.has_next) {
        button.remove();
        return;
      }

      button.disabled = false;
      button.textContent = originalText;
    } catch (error) {
      button.disabled = false;
      button.textContent = originalText;
      console.error(error);
      button.textContent = "Try again";
    }
  });
}