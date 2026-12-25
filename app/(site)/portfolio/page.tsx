import fs from 'fs';
import path from 'path';
import { WorkTile } from '@/components/site/Editorial';
import { projectMedia } from '@/components/site/projectMedia';

type Project = {
	id: string;
	num?: string;
	title: string;
	slug: string;
	description?: string;
	category: string;
	year: number;
	url?: string;
};

function getProjects(): Project[] {
	const filePath = path.join(process.cwd(), 'data', 'portfolio.json');
	const fileContents = fs.readFileSync(filePath, 'utf8');
	return JSON.parse(fileContents);
}

/** The first sentence of a description, for a tile. */
function firstSentence(text?: string): string | undefined {
	if (!text) return undefined;
	const match = text.match(/^.*?[.!?](\s|$)/);
	return (match ? match[0] : text).trim();
}

export default function PortfolioPage() {
	const projects = getProjects();

	return (
		<div className="wrap">
			<header className="page-head">
				<h1 className="display-1">
					All the work
				</h1>
				<p className="lede">
					{projects.length} projects since 2023: games, apps, illustration and identity.
				</p>
			</header>
			<div className="tiles">
				{projects.map((p) => {
					const { media, tone } = projectMedia(p.slug, p.title);
					return (
						<WorkTile
							key={p.id}
							href={`/portfolio/${p.slug}`}
							title={p.title}
							kind={p.category}
							year={p.year}
							blurb={firstSentence(p.description)}
							tone={tone}
							media={media}
						/>
					);
				})}
			</div>
			<a href="/" className="text-link back-link">
				Back to home
			</a>
		</div>
	);
}
