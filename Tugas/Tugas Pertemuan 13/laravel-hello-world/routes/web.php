<?php

use App\Http\Controllers\SiteController;
use App\Http\Controllers\WelcomeController;
use Illuminate\Support\Facades\Route;

Route::view('/', 'welcome')->name('home');

Route::get('/helo', function (): string {
    return 'Hello World';
})->name('demo.helo');

Route::get('/hello', [WelcomeController::class, 'beriSalam'])->name('demo.hello');

Route::get('/halo', function (): string {
    return 'Halo, bro';
})->name('demo.halo');

Route::get('/halo-juga', [SiteController::class, 'haloJuga'])->name('demo.halo-juga');
