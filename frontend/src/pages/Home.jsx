import React, { useState } from 'react';
import { motion as Motion, AnimatePresence } from 'framer-motion';
import { useQuery } from '@tanstack/react-query';
import { getMarginalia, getManuscripts, getStats } from '../api';
import { BarChart3, BookOpen, Layers } from 'lucide-react';
import MarginaliaTile from '../components/MarginaliaTile';
import MapCanvas from '../components/MapCanvas';

const Home = () => {
    const [filter, setFilter] = useState('all');

    // Real Data Fetching
    const { data: marginalia = [], isLoading: isMargLoading } = useQuery({
        queryKey: ['marginalia', filter],
        queryFn: () => getMarginalia(filter === 'all' ? {} : { motif: filter }),
    });

    const { data: manuscripts = [] } = useQuery({
        queryKey: ['manuscripts'],
        queryFn: getManuscripts,
    });

    const { data: stats } = useQuery({
        queryKey: ['stats'],
        queryFn: getStats,
    });

    return (
        <main className="pt-32 pb-20 max-w-7xl mx-auto px-6">
            {/* Intro Section */}
            <section id="intro" className="mb-20 grid lg:grid-cols-2 gap-12 items-center">
                <div className="max-w-2xl">
                    <Motion.h2
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="text-5xl mb-6 leading-tight"
                    >
                        Curated <span className="text-bronze italic">Marginalia</span> Discovery
                    </Motion.h2>
                    <Motion.p
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.1 }}
                        className="manuscript-text text-xl mb-8"
                    >
                        Browsing detected motifs from the Wellcome Collection repository.
                        Our detection pipeline has isolated these fragments from the margins of thousands of folios.
                    </Motion.p>

                    <div className="flex gap-2">
                        {['all', 'dragon', 'knight', 'grotesque', 'human_figure', 'hybrid_creature'].map((cat) => (
                            <button
                                key={cat}
                                onClick={() => setFilter(cat)}
                                className={`px-4 py-1.5 text-[11px] uppercase tracking-widest border transition-all rounded-sm ${filter === cat
                                    ? 'bg-bronze border-bronze text-charcoal font-bold'
                                    : 'border-bronze/30 text-bronze/60 hover:border-bronze/60'
                                    }`}
                            >
                                {cat}
                            </button>
                        ))}
                    </div>
                </div>

                <div id="map" className="relative group">
                    <MapCanvas manuscripts={manuscripts} marginalia={marginalia} filter={filter} />
                    <div className="absolute inset-0 pointer-events-none border border-bronze/30 group-hover:border-bronze/50 transition-colors" />
                </div>
            </section>

            {/* Gallery Section */}
            <div className="accent-line max-w-lg mb-12" />

            {isMargLoading ? (
                <div className="py-40 text-center animate-pulse">
                    <p className="manuscript-text text-vellum/30 italic text-xl">
                        Unrolling the digital parchment...
                    </p>
                </div>
            ) : (
                <section id="gallery" className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                    <AnimatePresence mode="popLayout">
                        {marginalia.map((item, idx) => (
                            <MarginaliaTile key={item.id} item={item} index={idx} />
                        ))}
                    </AnimatePresence>
                </section>
            )}

            {/* Analytics Section */}
            <section id="analytics" className="mt-32 mb-20 scroll-mt-24">
                <h3 className="text-3xl font-serif text-vellum-paper mb-10 flex items-center gap-3">
                    <BarChart3 className="w-8 h-8 text-bronze" />
                    Corpus Analytics
                </h3>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <div className="vellum-card p-6 border border-bronze/20 bg-charcoal/40 text-center">
                        <BookOpen className="w-8 h-8 text-bronze mx-auto mb-4 opacity-80" />
                        <div className="text-4xl font-serif text-vellum-paper mb-2">{stats?.manuscripts || 0}</div>
                        <div className="text-xs uppercase tracking-widest text-bronze/60">Manuscripts Ingested</div>
                    </div>
                    <div className="vellum-card p-6 border border-bronze/20 bg-charcoal/40 text-center">
                        <Layers className="w-8 h-8 text-bronze mx-auto mb-4 opacity-80" />
                        <div className="text-4xl font-serif text-vellum-paper mb-2">{stats?.folios || 0}</div>
                        <div className="text-xs uppercase tracking-widest text-bronze/60">Folios Analyzed</div>
                    </div>
                    <div className="vellum-card p-6 border border-bronze/20 bg-charcoal/40 text-center">
                        <div className="w-8 h-8 border border-example mx-auto mb-4 flex items-center justify-center rounded-full bg-bronze/10 text-bronze font-serif italic text-lg">M</div>
                        <div className="text-4xl font-serif text-vellum-paper mb-2">{stats?.marginalia || 0}</div>
                        <div className="text-xs uppercase tracking-widest text-bronze/60">Fragments Detected</div>
                    </div>
                </div>
            </section>

            {/* Empty State Fallback */}
            {!isMargLoading && marginalia.length === 0 && (
                <Motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="py-40 text-center"
                >
                    <div className="accent-line max-w-xs mx-auto mb-8" />
                    <p className="manuscript-text text-vellum/40 italic text-xl">
                        No fragments of this nature discovered in the current parchment selection.
                    </p>
                </Motion.div>
            )}
        </main>
    );
};

export default Home;
