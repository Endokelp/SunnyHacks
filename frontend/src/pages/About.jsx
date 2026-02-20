import React from 'react';
import { motion as Motion } from 'framer-motion';
import { Info, Code, Github, ExternalLink } from 'lucide-react';

const About = () => {
    return (
        <main className="pt-32 pb-20 max-w-4xl mx-auto px-6">
            <Motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="mb-16"
            >
                <div className="flex items-center gap-4 mb-6">
                    <div className="p-3 border border-bronze/20 rounded-full bg-bronze/5">
                        <Info className="w-8 h-8 text-bronze" />
                    </div>
                    <h1 className="text-4xl font-serif text-vellum-paper">
                        About <span className="text-bronze italic">SunnyHacks</span> Project
                    </h1>
                </div>

                <div className="prose prose-invert prose-lg max-w-none text-vellum/80">
                    <p className="manuscript-text text-2xl leading-relaxed text-vellum mb-8">
                        The Medieval Marginalia Explorer is a submission for **SunnyHacks 2026**.
                        It uses a custom computer vision pipeline to unearth the hidden "drolleries" —
                        dragons, knights fighting snails, and other grotesques — from the margins of medieval manuscripts.
                    </p>

                    <div className="grid md:grid-cols-2 gap-8 my-12">
                        <div className="vellum-card p-8 border border-bronze/20 bg-charcoal/40 relative overflow-hidden group">
                            <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                                <Code className="w-24 h-24" />
                            </div>
                            <h3 className="text-xl font-serif text-bronze mb-4">The Challenge</h3>
                            <p className="text-sm leading-relaxed">
                                Medieval manuscripts are vast and often unindexed. Finding specific motifs requires manually scanning thousands of pages within
                                massive repositories like the **British Library** and **Wellcome Collection**.
                                We automate this discovery process using AI.
                            </p>
                        </div>
                        <div className="vellum-card p-8 border border-bronze/20 bg-charcoal/40 relative overflow-hidden group">
                            <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                                <Github className="w-24 h-24" />
                            </div>
                            <h3 className="text-xl font-serif text-bronze mb-4">The Tech Stack</h3>
                            <ul className="text-sm space-y-2 list-disc list-inside">
                                <li><strong>YOLOv11</strong> Custom Object Detection</li>
                                <li><strong>ResNet50</strong> Classification</li>
                                <li><strong>FastAPI</strong> + SQLite Backend</li>
                                <li><strong>React 19</strong> + Vite Frontend</li>
                                <li><strong>Leaflet</strong> for Geospatial Mapping</li>
                            </ul>
                        </div>
                    </div>

                    <h3 className="text-2xl font-serif text-vellum-paper mb-6">How It Works</h3>
                    <div className="space-y-8 mb-12">
                        <div className="flex gap-4">
                            <span className="flex-shrink-0 w-8 h-8 flex items-center justify-center rounded-full bg-bronze text-charcoal font-bold">1</span>
                            <div>
                                <h4 className="font-bold text-vellum-paper mb-1">Ingestion</h4>
                                <p className="text-sm text-vellum/60">
                                    We processed 4 seminal manuscripts: the *Luttrell Psalter*, *Smithfield Decretals*,
                                    *Queen Mary Psalter*, and a Cambridge University manuscript.
                                    High-resolution images were sourced via IIIF from the British Library and Wellcome Collection.
                                </p>
                            </div>
                        </div>
                        <div className="flex gap-4">
                            <span className="flex-shrink-0 w-8 h-8 flex items-center justify-center rounded-full bg-bronze text-charcoal font-bold">2</span>
                            <div>
                                <h4 className="font-bold text-vellum-paper mb-1">Detection Pipeline</h4>
                                <p className="text-sm text-vellum/60">
                                    Our fine-tuned YOLOv11 model scans each folio to distinguish "margins" from "content".
                                    Detected regions are then passed to a ResNet50 classifier to identify specific motifs
                                    like *dragons*, *knights*, and *grotesques*.
                                </p>
                            </div>
                        </div>
                        <div className="flex gap-4">
                            <span className="flex-shrink-0 w-8 h-8 flex items-center justify-center rounded-full bg-bronze text-charcoal font-bold">3</span>
                            <div>
                                <h4 className="font-bold text-vellum-paper mb-1">Curation & Mapping</h4>
                                <p className="text-sm text-vellum/60">
                                    36 unique fragments were isolated and geolocated to their monastery of origin.
                                    The "Source" links in the gallery take you directly to the original folio in the
                                    source institution's viewer.
                                </p>
                            </div>
                        </div>
                    </div>

                    <div className="accent-line my-12" />

                    <div className="text-center">
                        <h3 className="text-xl font-serif text-vellum-paper mb-8 italic">Created for SunnyHacks 2026</h3>
                        <a
                            href="#"
                            className="inline-flex items-center gap-2 px-6 py-3 border border-bronze/40 rounded-sm hover:bg-bronze/10 transition-colors cursor-pointer group"
                        >
                            <Github className="w-5 h-5 text-bronze group-hover:text-vellum transition-colors" />
                            <span className="uppercase tracking-widest text-xs font-bold text-bronze group-hover:text-vellum transition-colors">View Source Code</span>
                        </a>
                    </div>
                </div>
            </Motion.div>
        </main>
    );
};

export default About;
