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
		 * Match all paths except:
		 * - api (API routes)
		 * - _next/static (Next.js static files)
		 * - _next/image (Next.js optimized images)
		 * - favicon.ico (site icon)
		 * - images (public assets, including the map background)
		 */
		'/((?!api|_next/static|_next/image|favicon.ico|images).*)',
	],
};
