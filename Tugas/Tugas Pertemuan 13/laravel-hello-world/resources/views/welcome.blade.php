@extends('layouts.app')

@section('content')
    <section class="hero" aria-labelledby="judul">
        <div>
            <p class="eyebrow">PBKK C / Pertemuan 13</p>
            <h1 id="judul">Hello World <span>Laravel</span></h1>
            <p class="hero-description">Empat contoh untuk memahami routing, controller, dan Blade di Laravel 13.</p>
            <a class="hero-link" href="#demonstrasi">Buka demonstrasi <span aria-hidden="true">↓</span></a>
        </div>
        <div class="code-panel" aria-label="Contoh closure di routes/web.php">
            <div class="code-header">
                <span aria-hidden="true">●</span>
                <code>routes/web.php</code>
            </div>
            <pre><code><span class="code-call">Route</span>::get(<span class="code-string">'/helo'</span>, function () {
    <span class="code-keyword">return</span> <span class="code-string">'Hello World'</span>;
});</code></pre>
            <div class="code-response"><span>GET /helo</span><span>→</span><strong>Hello World</strong></div>
        </div>
    </section>

    <section id="demonstrasi" class="demos" aria-labelledby="judul-demonstrasi">
        <h2 id="judul-demonstrasi">Jalur demonstrasi</h2>
        <ul class="route-grid">
            <li><a class="route-card" href="{{ route('demo.helo', absolute: false) }}">
                <span class="route-kind">Closure route</span>
                <span class="route-path"><code>/helo</code> <span aria-hidden="true">↗</span></span>
                <span class="route-result">Hello World</span>
            </a></li>
            <li><a class="route-card" href="{{ route('demo.hello', absolute: false) }}">
                <span class="route-kind">Controller</span>
                <span class="route-path"><code>/hello</code> <span aria-hidden="true">↗</span></span>
                <span class="route-result">Hello World</span>
            </a></li>
            <li><a class="route-card" href="{{ route('demo.halo', absolute: false) }}">
                <span class="route-kind">Closure route</span>
                <span class="route-path"><code>/halo</code> <span aria-hidden="true">↗</span></span>
                <span class="route-result">Halo, bro</span>
            </a></li>
            <li><a class="route-card" href="{{ route('demo.halo-juga', absolute: false) }}">
                <span class="route-kind">Controller + Blade</span>
                <span class="route-path"><code>/halo-juga</code> <span aria-hidden="true">↗</span></span>
                <span class="route-result">halo juga, bro</span>
            </a></li>
        </ul>
    </section>
@endsection
