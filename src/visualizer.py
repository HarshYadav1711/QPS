"""
Visualizer class for plotting and animating quantum simulations
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter, FFMpegWriter
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, Optional, List
from .quantum_system import QuantumSystem


class Visualizer:
    """
    Visualization tools for quantum systems
    
    Supports:
    - Static plots of wavefunctions and probability densities
    - Animated time evolution
    - Interactive 3D plots
    - Export to MP4/GIF
    """
    
    def __init__(self, system: QuantumSystem):
        """
        Initialize visualizer
        
        Args:
            system: QuantumSystem to visualize
        """
        self.system = system
        
        # Plot style
        plt.style.use('seaborn-v0_8-darkgrid' if 'seaborn-v0_8-darkgrid' in plt.style.available else 'default')
    
    # ==================== 1D Visualization ====================
    
    def plot_wavefunction_1d(self, 
                            show_potential: bool = True,
                            show_probability: bool = True,
                            figsize: tuple = (12, 6)):
        """
        Plot 1D wavefunction
        
        Args:
            show_potential: Show potential energy
            show_probability: Show probability density
            figsize: Figure size
        """
        if self.system.dimensions != 1:
            raise ValueError("This method is for 1D systems only")
        
        if self.system.psi is None:
            raise ValueError("Wavefunction not initialized")
        
        fig, axes = plt.subplots(2 if show_probability else 1, 1, figsize=figsize)
        if not show_probability:
            axes = [axes]
        
        x = self.system.x
        psi = self.system.psi
        
        # Real and imaginary parts
        axes[0].plot(x, np.real(psi), label='Re(ψ)', linewidth=2)
        axes[0].plot(x, np.imag(psi), label='Im(ψ)', linewidth=2)
        axes[0].plot(x, np.abs(psi), label='|ψ|', linewidth=2, linestyle='--')
        axes[0].set_xlabel('Position x')
        axes[0].set_ylabel('Wavefunction ψ(x)')
        axes[0].set_title(f'Wavefunction at t = {self.system.time:.4f}')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        if show_probability:
            # Probability density
            prob = np.abs(psi) ** 2
            axes[1].plot(x, prob, linewidth=2, color='purple')
            axes[1].fill_between(x, prob, alpha=0.3, color='purple')
            axes[1].set_xlabel('Position x')
            axes[1].set_ylabel('Probability Density |ψ|²')
            axes[1].set_title('Probability Density')
            axes[1].grid(True, alpha=0.3)
            
            # Add potential
            if show_potential:
                ax2 = axes[1].twinx()
                V_normalized = self.system.potential / (np.max(self.system.potential) if np.max(self.system.potential) > 0 else 1)
                ax2.plot(x, V_normalized, 'r--', alpha=0.5, linewidth=2, label='V(x)')
                ax2.set_ylabel('Potential (normalized)', color='r')
                ax2.tick_params(axis='y', labelcolor='r')
                ax2.legend(loc='upper right')
        
        plt.tight_layout()
        return fig
    
    def animate_wavefunction(self, 
                            results: Dict,
                            filename: str = None,
                            fps: int = 30,
                            show_potential: bool = True,
                            figsize: tuple = (12, 8)):
        """
        Animate 1D wavefunction evolution
        
        Args:
            results: Results dictionary from Simulator.evolve()
            filename: Output filename (MP4 or GIF)
            fps: Frames per second
            show_potential: Show potential energy
            figsize: Figure size
        """
        if self.system.dimensions != 1:
            raise ValueError("This method is for 1D systems only")
        
        times = results['times']
        wavefunctions = results['wavefunctions']
        energies = results['energies']
        
        fig, axes = plt.subplots(2, 1, figsize=figsize)
        
        x = self.system.x
        
        # Initialize plots
        line_real, = axes[0].plot([], [], 'b-', linewidth=2, label='Re(ψ)')
        line_imag, = axes[0].plot([], [], 'g-', linewidth=2, label='Im(ψ)')
        line_abs, = axes[0].plot([], [], 'r--', linewidth=2, label='|ψ|')
        
        line_prob, = axes[1].plot([], [], 'purple', linewidth=2)
        fill_prob = axes[1].fill_between(x, 0, alpha=0.3, color='purple')
        
        # Setup axes
        axes[0].set_xlim(self.system.x_min, self.system.x_max)
        axes[0].set_ylim(-np.max(np.abs(wavefunctions)) * 1.1, np.max(np.abs(wavefunctions)) * 1.1)
        axes[0].set_xlabel('Position x')
        axes[0].set_ylabel('Wavefunction')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        axes[1].set_xlim(self.system.x_min, self.system.x_max)
        axes[1].set_ylim(0, np.max(np.abs(wavefunctions) ** 2) * 1.1)
        axes[1].set_xlabel('Position x')
        axes[1].set_ylabel('Probability Density |ψ|²')
        axes[1].grid(True, alpha=0.3)
        
        # Add potential
        if show_potential:
            ax2 = axes[1].twinx()
            V_normalized = self.system.potential / (np.max(self.system.potential) if np.max(self.system.potential) > 0 else 1)
            ax2.plot(x, V_normalized, 'r--', alpha=0.5, linewidth=2)
            ax2.set_ylabel('Potential (normalized)', color='r')
            ax2.tick_params(axis='y', labelcolor='r')
        
        title = axes[0].text(0.5, 1.05, '', transform=axes[0].transAxes, ha='center')
        
        def animate(frame):
            psi = wavefunctions[frame]
            prob = np.abs(psi) ** 2
            
            line_real.set_data(x, np.real(psi))
            line_imag.set_data(x, np.imag(psi))
            line_abs.set_data(x, np.abs(psi))
            
            line_prob.set_data(x, prob)
            
            # Update fill
            global fill_prob
            fill_prob.remove()
            fill_prob = axes[1].fill_between(x, prob, alpha=0.3, color='purple')
            
            title.set_text(f't = {times[frame]:.4f}, E = {energies[frame]:.4f}')
            
            return line_real, line_imag, line_abs, line_prob, title
        
        anim = FuncAnimation(fig, animate, frames=len(times), interval=1000/fps, blit=False)
        
        if filename:
            if filename.endswith('.gif'):
                writer = PillowWriter(fps=fps)
            else:
                writer = FFMpegWriter(fps=fps, bitrate=1800)
            anim.save(filename, writer=writer)
            print(f"Animation saved to {filename}")
        
        plt.tight_layout()
        return anim
    
    # ==================== 2D Visualization ====================
    
    def plot_2d_probability(self, 
                           use_plotly: bool = True,
                           show_potential: bool = False,
                           figsize: tuple = (10, 8)):
        """
        Plot 2D probability density
        
        Args:
            use_plotly: Use Plotly for interactive plot
            show_potential: Show potential overlay
            figsize: Figure size (for matplotlib)
        """
        if self.system.dimensions != 2:
            raise ValueError("This method is for 2D systems only")
        
        if self.system.psi is None:
            raise ValueError("Wavefunction not initialized")
        
        prob = np.abs(self.system.psi) ** 2
        
        if use_plotly:
            fig = go.Figure(data=go.Heatmap(
                x=self.system.y,
                y=self.system.x,
                z=prob,
                colorscale='Viridis',
                colorbar=dict(title='|ψ|²')
            ))
            
            fig.update_layout(
                title=f'Probability Density at t = {self.system.time:.4f}',
                xaxis_title='y',
                yaxis_title='x',
                width=800,
                height=700
            )
            
            return fig
        else:
            fig, ax = plt.subplots(figsize=figsize)
            im = ax.imshow(prob, extent=[self.system.y_min, self.system.y_max, 
                                        self.system.x_min, self.system.x_max],
                          origin='lower', aspect='auto', cmap='viridis')
            ax.set_xlabel('y')
            ax.set_ylabel('x')
            ax.set_title(f'Probability Density at t = {self.system.time:.4f}')
            plt.colorbar(im, ax=ax, label='|ψ|²')
            
            if show_potential:
                # Overlay potential contours
                ax.contour(self.system.Y.T, self.system.X.T, self.system.potential,
                          levels=10, colors='white', alpha=0.3, linewidths=1)
            
            return fig
    
    def animate_2d_probability(self,
                              results: Dict,
                              filename: str = None,
                              fps: int = 30,
                              figsize: tuple = (10, 8)):
        """
        Animate 2D probability density
        
        Args:
            results: Results dictionary from Simulator.evolve()
            filename: Output filename
            fps: Frames per second
            figsize: Figure size
        """
        if self.system.dimensions != 2:
            raise ValueError("This method is for 2D systems only")
        
        times = results['times']
        wavefunctions = results['wavefunctions']
        
        fig, ax = plt.subplots(figsize=figsize)
        
        # Initial frame
        prob = np.abs(wavefunctions[0]) ** 2
        im = ax.imshow(prob, extent=[self.system.y_min, self.system.y_max,
                                    self.system.x_min, self.system.x_max],
                      origin='lower', aspect='auto', cmap='viridis',
                      vmin=0, vmax=np.max(np.abs(wavefunctions) ** 2))
        
        ax.set_xlabel('y')
        ax.set_ylabel('x')
        plt.colorbar(im, ax=ax, label='|ψ|²')
        
        title = ax.set_title(f't = {times[0]:.4f}')
        
        def animate(frame):
            prob = np.abs(wavefunctions[frame]) ** 2
            im.set_array(prob)
            title.set_text(f't = {times[frame]:.4f}')
            return [im, title]
        
        anim = FuncAnimation(fig, animate, frames=len(times), interval=1000/fps, blit=True)
        
        if filename:
            if filename.endswith('.gif'):
                writer = PillowWriter(fps=fps)
            else:
                writer = FFMpegWriter(fps=fps, bitrate=1800)
            anim.save(filename, writer=writer)
            print(f"Animation saved to {filename}")
        
        plt.tight_layout()
        return anim
    
    def plot_3d_surface(self, component: str = 'probability'):
        """
        Plot 3D surface using Plotly (2D system)
        
        Args:
            component: 'probability', 'real', 'imag', or 'phase'
        """
        if self.system.dimensions != 2:
            raise ValueError("This method is for 2D systems only")
        
        if self.system.psi is None:
            raise ValueError("Wavefunction not initialized")
        
        if component == 'probability':
            z_data = np.abs(self.system.psi) ** 2
            title = 'Probability Density |ψ|²'
        elif component == 'real':
            z_data = np.real(self.system.psi)
            title = 'Re(ψ)'
        elif component == 'imag':
            z_data = np.imag(self.system.psi)
            title = 'Im(ψ)'
        elif component == 'phase':
            z_data = np.angle(self.system.psi)
            title = 'Phase arg(ψ)'
        else:
            raise ValueError(f"Unknown component: {component}")
        
        fig = go.Figure(data=[go.Surface(
            x=self.system.y,
            y=self.system.x,
            z=z_data,
            colorscale='Viridis'
        )])
        
        fig.update_layout(
            title=title,
            scene=dict(
                xaxis_title='y',
                yaxis_title='x',
                zaxis_title=component
            ),
            width=900,
            height=700
        )
        
        return fig
    
    # ==================== 3D Visualization ====================
    
    def plot_3d_isosurface(self, 
                          isoval: float = None,
                          use_pyvista: bool = False):
        """
        Plot 3D probability isosurface
        
        Args:
            isoval: Isovalue for surface (default: 50% of max)
            use_pyvista: Use PyVista for rendering (better quality)
        """
        if self.system.dimensions != 3:
            raise ValueError("This method is for 3D systems only")
        
        if self.system.psi is None:
            raise ValueError("Wavefunction not initialized")
        
        prob = np.abs(self.system.psi) ** 2
        
        if isoval is None:
            isoval = 0.5 * np.max(prob)
        
        if use_pyvista:
            try:
                import pyvista as pv
                
                # Create grid
                grid = pv.UniformGrid()
                grid.dimensions = np.array(prob.shape) + 1
                grid.origin = (self.system.x_min, self.system.y_min, self.system.z_min)
                grid.spacing = (self.system.dx, self.system.dy, self.system.dz)
                grid.cell_data["probability"] = prob.flatten(order="F")
                
                # Create isosurface
                contour = grid.contour([isoval])
                
                # Plot
                plotter = pv.Plotter()
                plotter.add_mesh(contour, color='cyan', opacity=0.7)
                plotter.show_grid()
                plotter.show()
                
                return plotter
            except ImportError:
                print("PyVista not available, using Plotly instead")
                use_pyvista = False
        
        if not use_pyvista:
            # Use Plotly
            from skimage import measure
            
            # Create isosurface using marching cubes
            verts, faces, _, _ = measure.marching_cubes(prob, isoval)
            
            # Scale vertices to actual coordinates
            verts[:, 0] = self.system.x_min + verts[:, 0] * self.system.dx
            verts[:, 1] = self.system.y_min + verts[:, 1] * self.system.dy
            verts[:, 2] = self.system.z_min + verts[:, 2] * self.system.dz
            
            fig = go.Figure(data=[go.Mesh3d(
                x=verts[:, 0],
                y=verts[:, 1],
                z=verts[:, 2],
                i=faces[:, 0],
                j=faces[:, 1],
                k=faces[:, 2],
                color='cyan',
                opacity=0.7
            )])
            
            fig.update_layout(
                title='3D Probability Isosurface',
                scene=dict(
                    xaxis_title='x',
                    yaxis_title='y',
                    zaxis_title='z'
                ),
                width=900,
                height=700
            )
            
            return fig
    
    # ==================== Analysis Plots ====================
    
    def plot_energy_evolution(self, results: Dict, figsize: tuple = (10, 5)):
        """
        Plot energy and probability conservation
        
        Args:
            results: Results dictionary from Simulator.evolve()
            figsize: Figure size
        """
        fig, axes = plt.subplots(1, 2, figsize=figsize)
        
        times = results['times']
        energies = results['energies']
        probabilities = results['probabilities']
        
        # Energy
        axes[0].plot(times, energies, linewidth=2)
        axes[0].set_xlabel('Time')
        axes[0].set_ylabel('Energy')
        axes[0].set_title('Energy Conservation')
        axes[0].grid(True, alpha=0.3)
        
        # Add statistics
        mean_E = np.mean(energies)
        std_E = np.std(energies)
        axes[0].axhline(mean_E, color='r', linestyle='--', alpha=0.5, label=f'Mean: {mean_E:.6f}')
        axes[0].fill_between(times, mean_E - std_E, mean_E + std_E, alpha=0.2, color='r')
        axes[0].legend()
        
        # Probability
        axes[1].plot(times, probabilities, linewidth=2, color='purple')
        axes[1].set_xlabel('Time')
        axes[1].set_ylabel('Total Probability')
        axes[1].set_title('Probability Conservation')
        axes[1].axhline(1.0, color='r', linestyle='--', alpha=0.5, label='Target: 1.0')
        axes[1].grid(True, alpha=0.3)
        axes[1].legend()
        
        plt.tight_layout()
        return fig
    
    def plot_position_expectation(self, results: Dict, figsize: tuple = (10, 4)):
        """
        Plot expectation value of position over time
        
        Args:
            results: Results dictionary from Simulator.evolve()
            figsize: Figure size
        """
        times = results['times']
        wavefunctions = results['wavefunctions']
        
        # Calculate position expectation at each time
        x_exp_list = []
        
        for psi in wavefunctions:
            self.system.psi = psi
            x_exp = self.system.position_expectation()
            x_exp_list.append(x_exp[0])
        
        fig, ax = plt.subplots(figsize=figsize)
        ax.plot(times, x_exp_list, linewidth=2)
        ax.set_xlabel('Time')
        ax.set_ylabel('<x>')
        ax.set_title('Position Expectation Value')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig
    
    def plot_two_particle_joint(self, joint_psi: np.ndarray, 
                               system1: QuantumSystem,
                               system2: QuantumSystem,
                               figsize: tuple = (10, 8)):
        """
        Plot joint probability for two-particle system
        
        Args:
            joint_psi: Joint wavefunction ψ(x1, x2)
            system1: First particle system
            system2: Second particle system
            figsize: Figure size
        """
        prob = np.abs(joint_psi) ** 2
        
        fig, ax = plt.subplots(figsize=figsize)
        im = ax.imshow(prob, extent=[system2.x_min, system2.x_max,
                                    system1.x_min, system1.x_max],
                      origin='lower', aspect='auto', cmap='viridis')
        ax.set_xlabel('Particle 2 Position (x₂)')
        ax.set_ylabel('Particle 1 Position (x₁)')
        ax.set_title('Joint Probability Density |ψ(x₁,x₂)|²')
        plt.colorbar(im, ax=ax, label='Probability')
        
        plt.tight_layout()
        return fig

