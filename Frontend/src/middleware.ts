import type { NextRequest } from "next/server";
import { NextResponse } from "next/server";

const authRoutes = ["/login", "/register"];
const publicRoutes = [...authRoutes, "/privacy-policy"];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  const hasAuthToken = request.cookies.has("access_token");

  if (pathname === "/") {
    return NextResponse.redirect(
      new URL(hasAuthToken ? "/map" : "/login", request.url),
    );
  }

  const isPublicRoute = publicRoutes.includes(pathname);

  if (!hasAuthToken && !isPublicRoute) {
    return NextResponse.redirect(new URL("/login", request.url));
  }

  if (hasAuthToken && authRoutes.includes(pathname)) {
    return NextResponse.redirect(new URL("/map", request.url));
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
    "/((?!api|_next/static|_next/image|favicon.ico|images).*)",
  ],
};
