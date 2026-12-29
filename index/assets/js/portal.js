// 文档目录的搜索直接过滤静态链接，禁用脚本时仍可浏览全部分类。
const search = document.querySelector('#doc-search');
if (search) {
  const categories = [...document.querySelectorAll('.library-group')];
  const status = document.querySelector('#search-status');
  search.addEventListener('input', () => {
    const terms = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let matches = 0;
    for (const category of categories) {
      let visible = 0;
      for (const item of category.querySelectorAll('li')) {
        const text = `${item.textContent} ${category.querySelector('h2').textContent}`.toLowerCase();
        const found = terms.every((term) => text.includes(term));
        item.hidden = !found;
        if (found) visible++;
      }
      category.hidden = visible === 0;
      matches += visible;
    }
    status.textContent = terms.length ? `找到 ${matches} 份文档` : '';
  });
}
