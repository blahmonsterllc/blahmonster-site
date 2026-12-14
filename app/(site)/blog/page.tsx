import { getBlogBindings } from '@/lib/blog/cf';
import { getAllPosts } from '@/lib/blog/store';

export const runtime = 'edge';
export const dynamic = 'force-dynamic';

function formatDate(iso: string): string {
	return new Date(`${iso}T12:00:00Z`).toLocaleDateString('en-US', {
		month: 'short',
		day: 'numeric',
		year: 'numeric',
		timeZone: 'UTC'
	});
}

export default async function BlogPage() {
	const db = getBlogBindings()?.DB;
	const posts = await getAllPosts(db);

	return (
		<div className="wrap">
			<header className="page-head">
				<div className="kicker">
					<span>Writing</span>
					<span>{posts.length} posts</span>
				</div>
				<h1 className="display-1">
					Notes from the <em>workbench</em>
				</h1>
				<p className="lede">
					Essays on building a one-person studio, making software, and drawing by hand.
				</p>
			</header>
			<ol className="posts">
				{posts.map((p, i) => (
					<li key={p.id} data-reveal style={{ '--stagger': `${Math.min(i, 8) * 50}ms` } as React.CSSProperties}>
						<a href={`/blog/${p.slug}`}>
							<span className="post-date">{formatDate(p.date)}</span>
							<span className="post-title">{p.title}</span>
							<span className="post-tag">{p.tag ?? 'post'}</span>
							<span className="post-arrow" aria-hidden="true">
								→
							</span>
						</a>
					</li>
				))}
			</ol>
			<a href="/" className="text-link back-link">
				← Back to home
			</a>
		</div>
	);
}
