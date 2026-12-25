// Links and copy for the things the homepage shows off. Change a URL here and
// the homepage, the nav and the redirects in next.config.mjs stay in step.

export const CEPHY_URL = 'https://cephy.blahmonster.com';
export const MARKWORD_URL = 'https://markword.blahmonster.com';
export const WORDCROSSING_URL = 'https://wordcrossing.blahmonster.com';
export const CHAINCREW_URL = 'https://chaincrew.blahmonster.com';

export type Game = {
	id: 'markword' | 'wordcrossing' | 'chaincrew';
	num: string;
	name: string;
	kind: string;
	blurb: string;
	facts: string[];
	url: string;
	cta: string;
};

export const games: Game[] = [
	{
		id: 'markword',
		num: 'G/01',
		name: 'Markword',
		kind: 'Word search',
		blurb:
			'A word search you play like a highlighter on a notebook page. Drag across any straight line and every real word counts.',
		facts: ['50k-word dictionary', 'New page daily', 'Hints'],
		url: MARKWORD_URL,
		cta: 'Play Markword'
	},
	{
		id: 'wordcrossing',
		num: 'G/02',
		name: 'Wordcrossing',
		kind: 'Daily crossword',
		blurb:
			'A daily crossword dressed as road signs. Same puzzle for everyone, timed and ranked, from a 5×5 Monday to a 9×9 weekend.',
		facts: ['New grid daily', '24k clued words', 'Ranked'],
		url: WORDCROSSING_URL,
		cta: 'Play Wordcrossing'
	},
	{
		id: 'chaincrew',
		num: 'G/03',
		name: 'Chain Crew',
		kind: 'Word chain',
		blurb:
			'A daily word chain you play with your people. Each word links to the next: sun → flower → pot → hole. Solve it together, live.',
		facts: ['Daily chain', 'Play live', 'iMessage'],
		url: CHAINCREW_URL,
		cta: 'Play Chain Crew'
	}
];

export const ticker = [
	'Markword',
	'Wordcrossing',
	'Chain Crew',
	'Cephy for Mac',
	'TapClick',
	'Hank',
	'Keepset',
	'Monster drawings',
	'Hardware, selectively'
];
