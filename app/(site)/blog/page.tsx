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
				<h1 className="display-1">
					Notes from the workbench
				</h1>
				<p className="lede">
					Essays on building a one-person studio, making software, and drawing by hand.
				</p>
			</header>
			<ul className="rows rows-posts">
				{posts.map((p) => (
					<li key={p.id}>
						<a href={`/blog/${p.slug}`}>
							<span className="row-title">{p.title}</span>
							<span className="row-side">{formatDate(p.date)}</span>
						</a>
					</li>
				))}
			</ul>
			<a href="/" className="text-link back-link">
				Back to home
			</a>
		</div>
	);
}
