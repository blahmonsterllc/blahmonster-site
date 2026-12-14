import { PostBody } from '@/components/blog/PostBody';
import { getBlogBindings } from '@/lib/blog/cf';
import { getPostBySlug } from '@/lib/blog/store';
import { notFound } from 'next/navigation';

export const runtime = 'edge';
export const dynamic = 'force-dynamic';

function formatDate(iso: string): string {
	return new Date(`${iso}T12:00:00Z`).toLocaleDateString('en-US', {
		month: 'long',
		day: 'numeric',
		year: 'numeric',
		timeZone: 'UTC'
	});
}

export default async function PostPage({ params }: { params: Promise<{ slug: string }> }) {
	const { slug } = await params;
	const db = getBlogBindings()?.DB;
	const post = await getPostBySlug(slug, db);

	if (!post) {
		notFound();
	}

	return (
		<div className="wrap">
			<article className="article">
				<header className="page-head">
					<div className="kicker">
						<span>{post.tag ?? 'Post'}</span>
						<span>{formatDate(post.date)}</span>
					</div>
					<h1 className="display-2">{post.title}</h1>
				</header>

				<div className="prose">
					<PostBody content={post.content} />
				</div>

				<a href="/blog" className="text-link back-link">
					← All writing
				</a>
			</article>
		</div>
	);
}
