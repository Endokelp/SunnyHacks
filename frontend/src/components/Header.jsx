import React from 'react';
import { motion as Motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { Search, Map as MapIcon, BarChart3, Info } from 'lucide-react';

const Header = () => {
    return (
        <header className="fixed top-0 left-0 w-full z-[2000] bg-charcoal/80 backdrop-blur-md border-b border-bronze/20">
            <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <Motion.div
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="flex items-center gap-4"
                >
                    <div className="w-10 h-10 border border-bronze/40 flex items-center justify-center transform rotate-45 bg-charcoal-light">
                        <span className="transform -rotate-45 font-serif text-xl font-bold text-bronze italic">M</span>
                    </div>
                    <div>
                        <h1 className="text-2xl font-serif tracking-tight text-vellum-paper">
                            Medieval <span className="text-bronze italic">Marginalia</span> Explorer
                        </h1>
                        <p className="text-[10px] uppercase tracking-[0.2em] text-bronze/60 font-medium">
                            Wellcome Collection Ingestion Pipeline v1.0
                        </p>
                    </div>
                </Motion.div>

                <nav className="hidden md:flex items-center gap-8">
                    {[
                        { name: 'Gallery', icon: Search, path: '/#gallery' },
                        { name: 'Map', icon: MapIcon, path: '/#map' },
                        { name: 'Analytics', icon: BarChart3, path: '/#analytics' },
                        { name: 'About', icon: Info, path: '/about' },
                    ].map((item, idx) => (
                        <Link
                            key={item.name}
                            to={item.path}
                            className="group flex items-center gap-2 text-sm font-medium text-vellum/60 hover:text-vellum transition-colors"
                        >
                            <item.icon className="w-4 h-4 text-bronze/40 group-hover:text-bronze transition-colors" />
                            {item.name}
                        </Link>
                    ))}
                </nav>

                <div className="flex items-center gap-4">
                    <button className="px-4 py-2 border border-bronze/30 text-xs font-medium text-bronze hover:bg-bronze/10 transition-all rounded-sm">
                        Launch Inquiry
                    </button>
                </div>
            </div>
        </header>
    );
};

export default Header;
