<?php

namespace Tests\Feature;

use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

class HelloWorldTest extends TestCase
{
    public function test_homepage_shows_the_assignment_and_links_to_all_demonstrations(): void
    {
        $this->get('/')
            ->assertOk()
            ->assertViewIs('welcome')
            ->assertSeeText('Hello World Laravel')
            ->assertSeeText('Pertemuan 13')
            ->assertSeeText('Faizal Aldy Armiriawan')
            ->assertSeeText('5025231266')
            ->assertSeeText('Teknik Informatika ITS')
            ->assertSee('href="/helo"', escape: false)
            ->assertSee('href="/hello"', escape: false)
            ->assertSee('href="/halo"', escape: false)
            ->assertSee('href="/halo-juga"', escape: false);
    }

    #[DataProvider('stringRoutes')]
    public function test_a_string_route_returns_the_exact_greeting(string $path, string $text): void
    {
        $this->get($path)
            ->assertOk()
            ->assertContent($text);
    }

    public static function stringRoutes(): array
    {
        return [
            'closure route' => ['/helo', 'Hello World'],
            'controller action' => ['/hello', 'Hello World'],
            'Halo Bro closure' => ['/halo', 'Halo, bro'],
        ];
    }

    public function test_halo_juga_renders_the_blade_view_with_the_greeting(): void
    {
        $this->get('/halo-juga')
            ->assertOk()
            ->assertViewIs('site.halo_juga')
            ->assertViewHas('salam', 'halo juga, bro')
            ->assertSeeText('halo juga, bro')
            ->assertSeeText('Kembali ke beranda')
            ->assertSee('href="/"', escape: false);
    }
}
