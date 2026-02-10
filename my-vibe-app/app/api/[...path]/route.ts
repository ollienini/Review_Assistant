import { NextRequest, NextResponse } from 'next/server';

export async function POST(req: NextRequest, { params }: { params: Promise<{ path: string[] }> }) {
    const { path } = await params;
    const pathStr = path.join('/');
    const targetUrl = `http://127.0.0.1:8000/api/${pathStr}`;

    console.log(`[Proxy] POST ${req.nextUrl.pathname} -> ${targetUrl}`);

    try {
        const bodyText = await req.text();

        const response = await fetch(targetUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: bodyText || undefined,
        });

        const data = await response.json();
        return NextResponse.json(data, { status: response.status });
    } catch (error) {
        console.error('[Proxy] Error:', error);
        return NextResponse.json({ error: 'Proxy failed', details: String(error) }, { status: 500 });
    }
}

export async function GET(req: NextRequest, { params }: { params: Promise<{ path: string[] }> }) {
    const { path } = await params;
    const pathStr = path.join('/');
    const targetUrl = `http://127.0.0.1:8000/api/${pathStr}`;

    console.log(`[Proxy] GET ${req.nextUrl.pathname} -> ${targetUrl}`);

    try {
        const response = await fetch(targetUrl);
        const data = await response.json();
        return NextResponse.json(data, { status: response.status });
    } catch (error) {
        console.error('[Proxy] Error:', error);
        return NextResponse.json({ error: 'Proxy failed', details: String(error) }, { status: 500 });
    }
}

export async function PUT(req: NextRequest, { params }: { params: Promise<{ path: string[] }> }) {
    const { path } = await params;
    const pathStr = path.join('/');
    const targetUrl = `http://127.0.0.1:8000/api/${pathStr}`;

    console.log(`[Proxy] PUT ${req.nextUrl.pathname} -> ${targetUrl}`);

    try {
        const bodyText = await req.text();
        const response = await fetch(targetUrl, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: bodyText || undefined,
        });
        const data = await response.json();
        return NextResponse.json(data, { status: response.status });
    } catch (error) {
        console.error('[Proxy] Error:', error);
        return NextResponse.json({ error: 'Proxy failed', details: String(error) }, { status: 500 });
    }
}

export async function DELETE(req: NextRequest, { params }: { params: Promise<{ path: string[] }> }) {
    const { path } = await params;
    const pathStr = path.join('/');
    const targetUrl = `http://127.0.0.1:8000/api/${pathStr}`;

    console.log(`[Proxy] DELETE ${req.nextUrl.pathname} -> ${targetUrl}`);

    try {
        const response = await fetch(targetUrl, { method: 'DELETE' });
        const data = await response.json();
        return NextResponse.json(data, { status: response.status });
    } catch (error) {
        console.error('[Proxy] Error:', error);
        return NextResponse.json({ error: 'Proxy failed', details: String(error) }, { status: 500 });
    }
}
