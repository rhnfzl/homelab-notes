const assert = require('node:assert/strict');

async function checkArticle() {
  const response = await fetch('http://127.0.0.1:3000/', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      url: 'http://article.example.test:8080/article.html',
      contentFormat: 'markdown',
    }),
  });
  assert.equal(response.status, 200);
  const article = await response.json();
  assert.equal(article.title, 'A paper catalogue for shared books');
  assert.match(article.content, /The Cedar Shelf Project uses one index card/);
  assert.doesNotMatch(article.content, /Example navigation menu|Example footer link/);
  console.log(article.title);
  console.log('Article text found. Navigation and footer excluded.');
}

checkArticle().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
