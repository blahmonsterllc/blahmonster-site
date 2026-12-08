import { NextResponse, type NextRequest } from 'next/server';

// markword.blahmonster.com serves the static game in public/markword/.
export function middleware(req: NextRequest) {
	const url = req.nextUrl.clone();
	if (url.pathname.startsWith('/markword/')) return NextResponse.next();
	url.pathname = url.pathname === '/' ? '/markword/index.html' : `/markword${url.pathname}`;
	return NextResponse.rewrite(url);
}

export const config = {
	matcher: [{ source: '/:path*', has: [{ type: 'host', value: 'markword.blahmonster.com' }] }]
};
