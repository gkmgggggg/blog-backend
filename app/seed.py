"""迁移前端 mockData 到数据库"""
import asyncio
from datetime import datetime
from nanoid import generate as nanoid
from sqlmodel import select
from app.database import create_db_and_tables, AsyncSessionLocal
from app.models.author import Author
from app.models.post import Post, PostStatus
from app.services.auth_service import ensure_admin_user


AUTHOR = {
    "id": "author-1",
    "name": "张明",
    "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=blog-author",
    "bio": "全栈开发工程师，热爱技术写作与开源分享。",
}

POSTS = [
    {
        "id": "post-1",
        "title": "React 19 新特性全面解析",
        "slug": "react-19-new-features",
        "excerpt": "React 19 带来了许多令人兴奋的新特性，包括 Actions、新的 Hooks、以及对 Web Components 的原生支持。",
        "content": "<h2>React 19 正式发布</h2><p>React 19 是一个重大版本更新，带来了许多开发者期待已久的功能。</p><h3>Actions</h3><p>Actions 是 React 19 中最重要的新特性之一。它简化了异步状态管理，让表单提交和数据突变变得更加简单。</p><h3>新的 Hooks</h3><ul><li><strong>useActionState</strong>：管理 Action 的状态</li><li><strong>useFormStatus</strong>：获取表单提交状态</li><li><strong>useOptimistic</strong>：乐观更新 UI</li></ul>",
        "cover_image": "https://images.unsplash.com/photo-1633356122544-f134324a6cee?w=800&auto=format&fit=crop",
        "tags": ["React", "JavaScript", "前端"],
        "category": "前端开发",
        "status": PostStatus.PUBLISHED,
        "views": 1240,
        "published_at": datetime(2024, 12, 1, 10, 0, 0),
        "created_at": datetime(2024, 12, 1, 8, 0, 0),
    },
    {
        "id": "post-2",
        "title": "TypeScript 5.x 类型体操实战指南",
        "slug": "typescript-5-type-gymnastics",
        "excerpt": "深入理解 TypeScript 高级类型，通过实战案例掌握条件类型、映射类型、模板字面量类型等高级特性。",
        "content": "<h2>TypeScript 高级类型</h2><p>TypeScript 的类型系统非常强大，掌握高级类型可以让你写出更安全、更优雅的代码。</p><h3>条件类型</h3><p>条件类型允许你根据类型条件选择不同的类型。</p><h3>映射类型</h3><p>映射类型可以基于现有类型创建新类型。</p>",
        "cover_image": "https://images.unsplash.com/photo-1516116216624-53e697fedbea?w=800&auto=format&fit=crop",
        "tags": ["TypeScript", "类型系统", "前端"],
        "category": "前端开发",
        "status": PostStatus.PUBLISHED,
        "views": 890,
        "published_at": datetime(2024, 11, 20, 12, 0, 0),
        "created_at": datetime(2024, 11, 20, 8, 0, 0),
    },
    {
        "id": "post-3",
        "title": "Tailwind CSS v4 重大变化与迁移指南",
        "slug": "tailwindcss-v4-migration-guide",
        "excerpt": "Tailwind CSS v4 采用全新架构，基于 CSS 原生变量和 @layer 规则，性能大幅提升。",
        "content": "<h2>Tailwind CSS v4 新架构</h2><p>Tailwind CSS v4 是一次革命性的重写，带来了更快的构建速度和更小的包体积。</p><h3>主要变化</h3><ul><li>使用 CSS 原生变量替代 JavaScript 配置</li><li>新的 @theme 指令</li><li>Vite 插件替代 PostCSS</li></ul>",
        "cover_image": "https://images.unsplash.com/photo-1507721999472-8ed4421c4af2?w=800&auto=format&fit=crop",
        "tags": ["CSS", "Tailwind", "前端"],
        "category": "前端开发",
        "status": PostStatus.PUBLISHED,
        "views": 654,
        "published_at": datetime(2024, 11, 10, 14, 0, 0),
        "created_at": datetime(2024, 11, 10, 8, 0, 0),
    },
    {
        "id": "post-4",
        "title": "Node.js 性能优化实践",
        "slug": "nodejs-performance-optimization",
        "excerpt": "通过实际案例分析 Node.js 应用的性能瓶颈，并提供针对性的优化策略。",
        "content": "<h2>Node.js 性能优化</h2><p>Node.js 应用的性能优化需要从多个维度进行分析和优化。</p><h3>内存管理</h3><p>V8 引擎的垃圾回收机制对应用性能有重要影响。</p>",
        "cover_image": "https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=800&auto=format&fit=crop",
        "tags": ["Node.js", "性能优化", "后端"],
        "category": "后端开发",
        "status": PostStatus.PUBLISHED,
        "views": 432,
        "published_at": datetime(2024, 10, 25, 16, 0, 0),
        "created_at": datetime(2024, 10, 25, 8, 0, 0),
    },
    {
        "id": "post-5",
        "title": "2025 年前端技术趋势展望",
        "slug": "2025-frontend-trends",
        "excerpt": "探讨 2025 年前端开发领域的重要趋势，包括 AI 辅助编程、边缘计算、WebAssembly 等。",
        "content": "<h2>2025 前端展望</h2><p>前端技术日新月异，2025 年将会有哪些重要趋势值得关注？</p><h3>AI 辅助开发</h3><p>AI 代码助手将进一步融入开发工作流，显著提升开发效率。</p>",
        "cover_image": "https://images.unsplash.com/photo-1485827404703-89b55fcc595e?w=800&auto=format&fit=crop",
        "tags": ["趋势", "前端", "2025"],
        "category": "技术趋势",
        "status": PostStatus.DRAFT,
        "views": 0,
        "published_at": None,
        "created_at": datetime(2024, 12, 10, 8, 0, 0),
    },
]


async def seed():
    await create_db_and_tables()
    async with AsyncSessionLocal() as session:
        # 创建管理员用户
        await ensure_admin_user(session)

        # 创建作者
        result = await session.exec(select(Author).where(Author.id == AUTHOR["id"]))
        if not result.first():
            author = Author(**AUTHOR)
            session.add(author)
            await session.commit()
            print(f"✓ 创建作者：{AUTHOR['name']}")
        else:
            print("→ 作者已存在，跳过")

        # 创建文章
        for post_data in POSTS:
            result = await session.exec(select(Post).where(Post.id == post_data["id"]))
            if not result.first():
                from app.utils.reading_time import calc_reading_time
                post = Post(
                    author_id=AUTHOR["id"],
                    reading_time=calc_reading_time(post_data["content"]),
                    updated_at=post_data["created_at"],
                    **{k: v for k, v in post_data.items()},
                )
                session.add(post)
                print(f"✓ 创建文章：{post_data['title']}")
            else:
                print(f"→ 文章已存在，跳过：{post_data['title']}")

        await session.commit()
        print("\n✅ 种子数据初始化完成！")
        print(f"   管理员账号：{__import__('app.config', fromlist=['settings']).settings.admin_email}")


if __name__ == "__main__":
    asyncio.run(seed())
