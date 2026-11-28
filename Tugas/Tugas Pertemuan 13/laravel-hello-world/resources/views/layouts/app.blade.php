<!doctype html>
<html lang="id">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>@yield('title', 'Hello World Laravel')</title>
    <link rel="stylesheet" href="{{ asset('css/hello-world.css') }}">
</head>
<body>
    <a class="skip-link" href="#konten">Lewati ke konten</a>
    <header class="site-header">
        <div class="shell header-inner">
            <a class="brand" href="{{ route('home', absolute: false) }}">
                <span class="brand-mark" aria-hidden="true">&lt;/&gt;</span>
                <span>Hello World Laravel</span>
            </a>
            <nav aria-label="Navigasi utama">
                <a class="nav-link" href="{{ route('home', absolute: false) }}#demonstrasi">Demonstrasi <span aria-hidden="true">↗</span></a>
            </nav>
        </div>
    </header>
    <main id="konten" class="shell">
        @yield('content')
    </main>
    <footer class="site-footer shell">
        <div>
            <strong>Faizal Aldy Armiriawan</strong>
            <span class="student-id">NRP 5025231266</span>
        </div>
        <span>Teknik Informatika ITS</span>
    </footer>
</body>
</html>
