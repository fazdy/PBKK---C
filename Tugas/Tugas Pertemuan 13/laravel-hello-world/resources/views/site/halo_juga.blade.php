@extends('layouts.app')

@section('title', 'Halo Juga | Hello World Laravel')

@section('content')
    <article class="greeting" aria-labelledby="judul-salam">
        <a class="back-link" href="{{ route('home', absolute: false) }}">
            <span aria-hidden="true">←</span> Kembali ke beranda
        </a>
        <p class="eyebrow">Controller + Blade</p>
        <h1 id="judul-salam">{{ $salam }}</h1>
        <p><code>SiteController::haloJuga()</code> mengirim teks salam ke Blade untuk ditampilkan di halaman ini.</p>
        <dl class="greeting-files">
            <div>
                <dt>Route</dt>
                <dd><code>GET /halo-juga</code></dd>
            </div>
            <div>
                <dt>View</dt>
                <dd><code>resources/views/site/halo_juga.blade.php</code></dd>
            </div>
        </dl>
    </article>
@endsection
