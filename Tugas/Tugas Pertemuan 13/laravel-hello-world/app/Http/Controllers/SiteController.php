<?php

namespace App\Http\Controllers;

use Illuminate\View\View;

class SiteController extends Controller
{
    public function haloJuga(): View
    {
        return view('site.halo_juga', [
            'salam' => 'halo juga, bro',
        ]);
    }
}
