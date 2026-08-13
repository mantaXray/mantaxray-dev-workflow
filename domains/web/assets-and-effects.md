# 资源与装饰性效果

## 1. 资源纪律

- 页面只能引用**确实存在**的资源文件；引用前确认文件在
- 未使用的源图、备选裁切、草稿放归档目录，不放页面引用的资源目录
- **字体自托管**：本地 `@font-face` + `unicode-range` 子集，换字体就重新生成本地文件，
  **不要指向字体 CDN**（离线加载与隐私两条理由，任一条都足够）

## 2. 装饰性 canvas / 动画

装饰层的硬规则（任何一条破了都会在低端设备或无障碍设置下变成真实故障）：

- `pointer-events: none` + `aria-hidden`，**永远在文字之下**
- 全页**共用一个** `requestAnimationFrame` 循环，不要每个实例各起一个
- 用 `IntersectionObserver` 在离屏时暂停
- 设备像素比封顶（如 2），帧率节流
- `prefers-reduced-motion` 下退化成**静态画面**，不是继续动但动得慢
- **不要用 `getImageData`**：它会污染 `file://` 下的 canvas 并抛异常，
  而「双击打开就能看」正是零构建站点的立身之本。遮罩与溶解用 `drawImage` +
  `globalCompositeOperation` 实现
- 悬停 / 扫描类点缀用 CSS keyframes，由 reduced-motion 的全局关闭规则统一兜住，
  **不要写 JS 驱动的悬停动画**

> 复用已有效果时**只挂载标记**，不要复制渲染器——复制出来的第二份永远不会跟着第一份改。
