import portfolioData from '../../../../data/portfolio.json';
import { projectMedia } from '@/components/site/projectMedia';

type PortfolioProject = {
	id: string;
	num?: string;
	title: string;
	slug: string;
	description?: string;
	category: string;
	year: number;
	url?: string;
	image?: string;
	imageAlt?: string;
};

const projects = portfolioData as PortfolioProject[];

export async function generateStaticParams() {
	return projects.map((project) => ({
		slug: project.slug
	}));
}

function linkLabel(url: string): string {
	if (url.includes('apps.apple.com')) return 'Get it on the App Store ↗';
	if (url.includes('amazon.com')) return 'Buy on Amazon ↗';
	if (url.includes('blahmonster.com')) return 'Open it ↗';
	return 'Visit the site ↗';
}

export default async function ProjectPage({ params }: { params: Promise<{ slug: string }> }) {
	const { slug } = await params;
	const project = projects.find((p) => p.slug === slug);

	if (!project) {
		return (
			<div className="wrap">
				<header className="page-head">
					<div className="kicker">
						<span>404</span>
						<span>Not found</span>
					</div>
					<h1 className="display-1">
						No such <em>project</em>
					</h1>
					<p className="lede">That project doesn&apos;t exist, or hasn&apos;t been published yet.</p>
				</header>
				<a href="/portfolio" className="text-link back-link">
					← All projects
				</a>
			</div>
		);
	}

	const { media, tone } = projectMedia(project.slug, project.title);
	const [lede, ...rest] = (project.description ?? '').split(/\n\n+/).filter(Boolean);
	const index = projects.findIndex((p) => p.slug === project.slug);
	const next = projects[(index + 1) % projects.length];

	return (
		<div className="wrap">
			<header className="page-head">
				<div className="kicker">
					<span>{project.num ?? 'Project'}</span>
					<span>
						{project.category} · {project.year}
					</span>
				</div>
				<h1 className="display-1">{project.title}</h1>
				{lede ? <p className="lede">{lede}</p> : null}
			</header>

			<div className={`project-hero pv-host tone-${tone}`} data-reveal>
				{media}
			</div>

			<div className="project-body">
				<div className="prose-lg" data-reveal>
					{rest.length ? rest.map((para, i) => <p key={i}>{para}</p>) : <p>{lede}</p>}
				</div>
				<aside data-reveal>
					<dl className="facts">
						<div>
							<dt>Category</dt>
							<dd>{project.category}</dd>
						</div>
						<div>
							<dt>Year</dt>
							<dd>{project.year}</dd>
						</div>
						{project.url ? (
							<div>
								<dt>Link</dt>
								<dd>
									<a href={project.url} target="_blank" rel="noopener noreferrer">
										{project.url.replace(/^https?:\/\//, '').replace(/\/.*$/, '')}
									</a>
								</dd>
							</div>
						) : null}
					</dl>
					{project.url ? (
						<div className="btn-row">
							<a href={project.url} target="_blank" rel="noopener noreferrer" className="pill pill-ink">
								{linkLabel(project.url)}
							</a>
						</div>
					) : null}
				</aside>
			</div>

			<div className="next-project" data-reveal>
				<span className="kicker">Next project</span>
				<a href={`/portfolio/${next.slug}`} className="display-2 next-link">
					{next.title} <span aria-hidden="true">→</span>
				</a>
			</div>

			<a href="/portfolio" className="text-link back-link">
				← All projects
			</a>
		</div>
	);
}
