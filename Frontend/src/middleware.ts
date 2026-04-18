import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

const publicRoutes = ['/login', '/register', '/privacy-policy', '/'];

export function middleware(request: NextRequest) {
	const { pathname } = request.nextUrl;

	const hasAuthToken = request.cookies.has('access_token');

	const isPublicRoute = publicRoutes.includes(pathname);

	if (!hasAuthToken && !isPublicRoute) {
		return NextResponse.redirect(new URL('/login', request.url));
	}

	if (hasAuthToken && isPublicRoute && pathname !== '/') {
		return NextResponse.redirect(new URL('/map', request.url));
	}

	return NextResponse.next();
}

export const config = {
	matcher: [
		/*
		 * Dopasuj wszystkie ścieżki z wyjątkiem:
		 * - api (ścieżki API)
		 * - _next/static (pliki statyczne Next.js)
		 * - _next/image (obrazy optymalizowane przez Next.js)
		 * - favicon.ico (ikona strony)
		 * - images (Twój folder w public/ z grafikami, m.in. tłem mapy)
		 */
		'/((?!api|_next/static|_next/image|favicon.ico|images).*)',
	],
};
